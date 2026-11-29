"""Submission and authenticated history contracts share the UI's versioned fixture."""
import json
from datetime import timedelta
from pathlib import Path

import httpx
from sqlalchemy import select

from app import mcp_server
from app.main import app
from app.models.agent import AgentActor, AgentTaskAssignment
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord
from app.schemas.task_brief import BriefWrite, TaskBrief
from app.services.task_brief_service import TaskBriefService
from tests.test_agent_discovery_report import begin_as_worker, frozen_working_day
from tests.test_delivery_scenarios import delivery_store

FIXTURE = json.loads((Path(__file__).resolve().parents[2] / 'frontend/src/test/fixtures/criterion-evidence-v1.json').read_text())


async def test_submitted_evidence_matches_rest_mcp_and_ui_fixture(delivery_store, frozen_working_day, monkeypatch):
    from tests import test_agent_discovery_report

    factory, scenario, _ = delivery_store
    original_seed = test_agent_discovery_report.seed_work

    async def seed_two_criteria(factory, scenario):
        task_id, assignment_id = await original_seed(factory, scenario)
        async with factory() as db:
            task = await db.get(Task, task_id)
            task.brief = {**task.brief, 'acceptance_criteria': [*task.brief['acceptance_criteria'], {'id': 'checks', 'text': 'Checks pass', 'revision': 1}]}
            await db.commit()
        return task_id, assignment_id

    monkeypatch.setattr(test_agent_discovery_report, 'seed_work', seed_two_criteria)
    server = mcp_server.create_mcp_server()
    mcp_server.set_mcp_session_factory(factory)
    transport = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app())
    worker_headers = {'X-Agent-API-Key': scenario.actor_keys[0]}
    verifier_headers = {'X-Agent-API-Key': scenario.actor_keys[1]}
    try:
        async with server.session_manager.run(), httpx.AsyncClient(transport=httpx.ASGITransport(app=transport), base_url='http://localhost:8001', headers={**worker_headers, 'Accept': 'application/json, text/event-stream'}) as mcp, httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
            begun = await begin_as_worker(factory, scenario, frozen_working_day, client, worker_headers)
            task_id = begun['task']['id']
            async with factory() as db:
                worker = await db.get(AgentActor, scenario.actors[0])
                worker.scopes = json.dumps(['work:execute', 'assignments:read', 'tasks:read'])
                verifier = await db.get(AgentActor, scenario.actors[1])
                verifier.scopes = json.dumps(['verification:write', 'verification:read', 'tasks:read'])
                await db.commit()

            async def read_history(target):
                rest = await client.get(f'/api/tasks/{target}/progress/history', headers=worker_headers)
                assert rest.status_code == 200, rest.text
                result = await mcp.post('/', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': 'agent_get_task_progress_history', 'arguments': {'task_id': target}}})
                assert result.status_code == 200, result.text
                assert not result.json()['result'].get('isError', False), result.text
                assert rest.json() == result.json()['result']['structuredContent']
                return rest.json()['items']

            async def submit(receipt, expected, key):
                candidate = expected['payload']['candidate']
                body = {'assignment_id': receipt['assignment']['id'], 'run_id': receipt['run']['id'], 'claim_id': receipt['claim_id'], 'claim_generation': receipt['claim_generation'], 'expected_task_version': receipt['task']['version'], 'summary': 'Delivered result', 'evidence': {'inspection': 'Complete'}, 'criterion_progress': expected['payload']['criteria'], 'artifact_links': expected['payload']['artifacts'], 'commit_url': candidate['commit_url']}
                response = await client.post('/api/agent/me/work/submit', headers={**worker_headers, 'Idempotency-Key': key}, json=body)
                assert response.status_code == 200, response.text
                return response.json()

            first = await submit(begun, FIXTURE['progress'][0], 'evidence-first')
            rows = await read_history(task_id)
            assert len(rows) == 1
            async with factory() as db:
                assert len((await db.scalars(select(TaskProgressRecord).where(TaskProgressRecord.original_task_id == task_id))).all()) == 1
                review = AgentTaskAssignment(task_id=task_id, actor_id=scenario.actors[1], purpose='verification', state='queued', task_version=first['task']['version'])
                db.add(review)
                await db.commit()
                review_id = review.id
            verdict = await client.post('/api/agent/me/reviews/verdict', headers={**verifier_headers, 'Idempotency-Key': 'evidence-reject', 'X-Agent-Rationale': 'Independent inspection', 'X-Correlation-ID': 'evidence-review'}, json={'assignment_id': review_id, 'expected_task_version': first['task']['version'], 'verdict': 'reject', 'reason': FIXTURE['reviews'][0]['reason'], 'evidence': {'inspection': 'Needs correction'}, 'rework_actor_id': scenario.actors[0]})
            assert verdict.status_code == 200, verdict.text
            assert await read_history(task_id) == rows
            async with factory() as db:
                task = await db.get(Task, task_id)
                brief = TaskBrief.model_validate(task.brief)
                brief.acceptance_criteria[0].text = 'Corrected result'
                task = await TaskBriefService(db).write(task_id, BriefWrite(expected_version=task.version, brief=brief))
                task.start_date, task.end_date = frozen_working_day, frozen_working_day + timedelta(days=1)
                # Set up a supervised execution assignment after rejection.
                provisional = await db.get(AgentTaskAssignment, verdict.json()['rework_assignment']['id'])
                provisional.state = 'cancelled'
                await db.flush()
                assignment = AgentTaskAssignment(task_id=task_id, actor_id=scenario.actors[0], purpose='execution', state='queued', queue_class='rework', queue_rank=0, task_version=task.version)
                db.add(assignment)
                await db.commit()
                actor = await db.get(AgentActor, scenario.actors[0])
                begin_body = {'assignment_id': assignment.id, 'queue_revision': actor.queue_revision, 'lease_seconds': 60}
            decision = await client.get('/api/agent/me/work', headers=worker_headers)
            assert decision.json()['state'] == 'start_assigned', decision.text
            response = await client.post('/api/agent/me/work/begin', headers={**worker_headers, 'Idempotency-Key': 'evidence-rework-begin'}, json=begin_body)
            assert response.status_code == 200, response.text
            second = await submit(response.json(), FIXTURE['progress'][1], 'evidence-corrected')
            assert second['task']['version'] == FIXTURE['task']['version']
            rows = await read_history(task_id)
            assert len(rows) == 2
            brief_page = await client.get(f'/api/tasks/{task_id}/brief/history', headers=worker_headers, params={'limit': 20, 'after_id': 0})
            assert brief_page.status_code == 200, brief_page.text
            snapshots = {item['revision']: item['payload'] for item in brief_page.json()['items']}
            assert snapshots[rows[1]['brief_revision']]['acceptance_criteria'][0]['text'] == 'Corrected result'
            assert [row['criterion_texts'][0]['text'] for row in rows] == ['Correct result', 'Corrected result']
            assert [row['criterion_texts'] for row in rows] == [row['criterion_texts'] for row in FIXTURE['progress']]
            assert [row['task_version'] for row in rows] == [item['task_version'] for item in FIXTURE['progress']]
            for row, expected in zip(rows, FIXTURE['progress'], strict=True):
                assert row['brief_revision'] == expected['brief_revision']
                assert row['artifact_revision'] == expected['artifact_revision']
                assert {k: row['payload'][k] for k in ('criteria', 'artifacts')} == {k: expected['payload'][k] for k in ('criteria', 'artifacts')}
                assert {k: v for k, v in row['payload']['candidate'].items() if k not in ('assignment_id', 'run_id')} == {k: v for k, v in expected['payload']['candidate'].items() if k not in ('assignment_id', 'run_id')}
            assert rows[0]['principal_id'] is not None and rows[0]['principal_id'] == rows[1]['principal_id']
            assert rows[0]['payload']['candidate']['assignment_id'] == begun['assignment']['id']
            assert rows[1]['payload']['candidate']['assignment_id'] == response.json()['assignment']['id']
            assert rows[0]['payload']['candidate']['run_id'] == begun['run']['id']
            assert rows[1]['payload']['candidate']['run_id'] == response.json()['run']['id']
            assert rows[0]['payload']['candidate']['run_id'] != rows[1]['payload']['candidate']['run_id']
            reviews = await client.get(f'/api/tasks/{task_id}/reviews', headers=worker_headers)
            assert reviews.status_code == 200, reviews.text
            assert {k: reviews.json()[0][k] for k in ('task_version', 'brief_revision', 'artifact_revision', 'verdict', 'kind', 'reason', 'evidence')} == {k: FIXTURE['reviews'][0][k] for k in ('task_version', 'brief_revision', 'artifact_revision', 'verdict', 'kind', 'reason', 'evidence')}
            assert reviews.json()[0]['principal_id'] is not None
            assert await read_history(scenario.tasks['closed_urgent']) == FIXTURE['legacy_progress']
    finally:
        mcp_server.reset_mcp_session_factory()
