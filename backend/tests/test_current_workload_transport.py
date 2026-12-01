"""Authenticated workload reads use current effort and respect project visibility."""
import json
from datetime import UTC, datetime

import httpx

from app import mcp_server
from app.models.identity import ProjectMembership, WorkspaceMembership
from app.models.task import Task
from app.models.task_replacement import TaskReplacement
from app.services.agent_service import hash_api_key
from app.services.identity_service import IdentityService
from tests.test_capacity_adjustments import client, managed, restore_settings_cache, shared_person  # noqa: F401
from tests.test_review_provenance import database_engines
from tests.test_team_pm_dispatch import db_session_factory as db_session_factory  # noqa: F401


@database_engines
async def test_authenticated_workload_reads(db_session, db_session_factory, profile_factory,
                                            team_member_factory, actor_factory, monkeypatch):
    db = db_session
    await managed(db, db_session_factory, monkeypatch)
    monkeypatch.setattr(mcp_server, '_session_factory', db_session_factory)
    _, projects, (visible, private) = await shared_person(db, profile_factory, team_member_factory)
    actor = await actor_factory(role='pm', scopes=json.dumps(['team:read', 'planning:read', 'tasks:read']),
                                api_key_hash=hash_api_key('workload-reader'))
    identity = await IdentityService(db).actor_context(actor)
    db.add(WorkspaceMembership(principal_id=identity.principal_id, role='member'))
    db.add(ProjectMembership(project_id=projects[0].id, principal_id=identity.principal_id, role='manager'))
    db.add_all([
        Task(title='Delivered', iteration_id=visible.iteration_id, project_id=projects[0].id,
             assignee_id=visible.id, status='closed', effort_hours=100),
        Task(title='Private work', iteration_id=private.iteration_id, project_id=projects[1].id,
             assignee_id=private.id, status='active', effort_hours=120),
    ])
    superseded = Task(title='Superseded', iteration_id=visible.iteration_id, project_id=projects[0].id,
                      assignee_id=visible.id, canceled_at=datetime.now(UTC), effort_hours=100)
    successor = Task(title='Successor', iteration_id=visible.iteration_id, project_id=projects[0].id, status='closed')
    target = Task(title='New work', iteration_id=visible.iteration_id, project_id=projects[0].id, effort_hours=1)
    db.add_all([superseded, successor, target])
    await db.flush()
    db.add(TaskReplacement(project_id=projects[0].id, original_task_id=superseded.id,
                           replacement_task_id=successor.id, disposition='supersession', reason='Delivered elsewhere'))
    await db.commit()
    member_id, private_id, target_id = visible.id, private.id, target.id
    async with client() as api:
        response = await api.get(f'/api/team-members/{member_id}/workload', headers={'X-Agent-API-Key': 'workload-reader'})
        assert response.status_code == 200, response.text
        rest = response.json()
        assert (rest['allocated_hours'], rest['allocated_days'], rest['workload_percent'], rest['workload_status']) == (0, 0, 0, 'green')
        assert rest['free_hours'] == rest['capacity_hours']
        recommendation = await api.get(f'/api/tasks/{target_id}/assignee-recommendations', headers={'X-Agent-API-Key': 'workload-reader'})
        assert recommendation.status_code == 200, recommendation.text
        assert any(row['team_member_id'] == member_id and 'Workload is red' not in row['workload_warnings'] for row in recommendation.json())
        denied = await api.get(f'/api/team-members/{private_id}/workload', headers={'X-Agent-API-Key': 'workload-reader'})
        assert denied.status_code in (403, 404)
    server = mcp_server.create_mcp_server()
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app())
    async with server.session_manager.run(), httpx.AsyncClient(transport=httpx.ASGITransport(app=application),
            base_url='http://localhost:8001', headers={'X-Agent-API-Key': 'workload-reader',
            'Accept': 'application/json, text/event-stream'}) as api:
        async def call(member):
            response = await api.post('/', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                'params': {'name': 'workspace_get_team_member_workload', 'arguments': {'member_id': member}}})
            assert response.status_code == 200, response.text
            return response.json()['result']
        result = await call(member_id)
        assert not result['isError'], result
        assert json.loads(result['content'][0]['text']) == rest
        rec = await api.post('/', json={'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call',
            'params': {'name': 'recommendations_for_task', 'arguments': {'task_id': target_id}}})
        assert rec.status_code == 200, rec.text
        rec_result = rec.json()['result']
        assert not rec_result['isError'] and [json.loads(item['text']) for item in rec_result['content']] == recommendation.json()
        denied = await call(private_id)
        assert denied['isError'] or not denied['content'] or json.loads(denied['content'][0]['text']) is None
        async with db_session_factory() as update:
            from app.models.team_member import TeamMember
            row = await update.get(TeamMember, member_id)
            row.availability_percent = 0
            await update.commit()
        zero = await call(member_id)
        zero_body = json.loads(zero['content'][0]['text'])
        assert (zero_body['allocated_hours'], zero_body['capacity_hours'], zero_body['free_hours'], zero_body['workload_status']) == (0, 0, 0, 'green')
        async with client() as rest_api:
            zero_rest = await rest_api.get(f'/api/team-members/{member_id}/workload', headers={'X-Agent-API-Key': 'workload-reader'})
            assert zero_rest.status_code == 200 and zero_rest.json() == zero_body
        async with db_session_factory() as update:
            row = await update.get(TeamMember, member_id)
            row.availability_percent = 100
            update.add(Task(title='Current work', iteration_id=row.iteration_id, project_id=projects[0].id,
                            assignee_id=member_id, status='active', effort_hours=100))
            await update.commit()
        overloaded = json.loads((await call(member_id))['content'][0]['text'])
        assert overloaded['allocated_hours'] == 100 and overloaded['workload_status'] == 'red'
        async with client() as rest_api:
            current_rest = await rest_api.get(f'/api/team-members/{member_id}/workload', headers={'X-Agent-API-Key': 'workload-reader'})
            assert current_rest.status_code == 200 and current_rest.json() == overloaded
            overloaded_rec = await rest_api.get(f'/api/tasks/{target_id}/assignee-recommendations', headers={'X-Agent-API-Key': 'workload-reader'})
            assert overloaded_rec.status_code == 200
            row = next(item for item in overloaded_rec.json() if item['team_member_id'] == member_id)
            assert 'Workload is red' in row['workload_warnings']
        rec = await api.post('/', json={'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
            'params': {'name': 'recommendations_for_task', 'arguments': {'task_id': target_id}}})
        assert rec.status_code == 200
        result = rec.json()['result']
        assert not result['isError']
        assert [json.loads(item['text']) for item in result['content']] == overloaded_rec.json()
