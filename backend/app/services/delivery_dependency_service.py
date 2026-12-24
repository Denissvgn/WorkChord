"""Authorized delivery readiness, global cycles and downstream evidence invalidation."""

from collections import defaultdict, deque
import json

from sqlalchemy import or_, select

from app.utils.not_found import NotFoundError
from app.authority import AuthorityError, internal_authority, require_project
from app.commands import PlanningConflict, atomic_command, lock_planning
from app.models.delivery_dependency import DeliveryDependency
from app.models.iteration import Iteration
from app.models.project import ProjectMilestone
from app.models.task import Task, TaskDependency
from app.refusal_next_steps import AUTHORITY_TEAM_MANAGER


def reopen_step(target, then=""):
    """The project manager's repair for a closed prerequisite whose acceptance no longer matches its version.

    ``PUT /api/tasks/{id}/status`` refuses every move out of closed; only the
    audited task command ``reopen`` does it. The returned command is complete:
    sent as it is, it reopens the task at the version the hold was read from.
    """
    payload = {"action": "reopen", "expected_version": target.version,
               "reason": "Its acceptance no longer matches its current version; resubmit it for independent review."}
    command = {"rest": f"POST /api/tasks/{target.id}/commands", "mcp": "agent_apply_task_command",
               "mcp_arguments": {"task_id": target.id, "payload": payload}, "payload": payload,
               "authority": AUTHORITY_TEAM_MANAGER}
    action = (f"Reopen task {target.id}: its acceptance no longer matches its current version. Send the task command "
              f"'reopen' with POST /api/tasks/{target.id}/commands (MCP: agent_apply_task_command) and expected_version "
              f"{target.version}; PUT /api/tasks/{target.id}/status cannot move a closed task. A project manager sends it, "
              f"or the project's PM agent with planning:write and the manager role. It must then be resubmitted and accepted again "
              f"by the independent reviewer{then}.")
    return action, command


class DeliveryDependencyService:
    def __init__(self, db):
        self.db = db

    async def graph(self):
        """Only identifiers enter the internal graph; no hidden work is serialized."""
        graph = defaultdict(set)
        with internal_authority(self.db):
            for task_id, parent, milestone in (await self.db.execute(select(Task.id, Task.parent_id, Task.milestone_id))).all():
                graph[("task", task_id)]
                if parent:
                    graph[("task", parent)].add(("task", task_id))
                if milestone:
                    graph[("milestone", milestone)].add(("task", task_id))
            for source, target in (await self.db.execute(select(TaskDependency.task_id, TaskDependency.depends_on_id))).all():
                graph[("task", source)].add(("task", target))
            for source, task, milestone in (await self.db.execute(select(DeliveryDependency.task_id,
                DeliveryDependency.prerequisite_task_id, DeliveryDependency.prerequisite_milestone_id))).all():
                graph[("task", source)].add(("task", task) if task else ("milestone", milestone))
        return graph

    async def validate_cycles(self):
        graph = await self.graph()
        remaining = {node: len(targets) for node, targets in graph.items()}
        reverse = defaultdict(set)
        for node, targets in graph.items():
            for target in targets:
                reverse[target].add(node)
                remaining.setdefault(target, 0)
        queue = deque(node for node, count in remaining.items() if count == 0)
        while queue:
            node = queue.popleft()
            for parent in reverse[node]:
                remaining[parent] -= 1
                if remaining[parent] == 0:
                    queue.append(parent)
            remaining.pop(node)
        if remaining:
            raise PlanningConflict("delivery_dependency_cycle", "This change would create a delivery dependency cycle.")

    async def projection(self, task_id, *, proposed_policy=None, for_acceptance=False):
        """Each delivery prerequisite of a task, whether it is ready, and why not.

        Readiness is for starting the task: a task prerequisite without a target branch
        that an agent verifier accepted and that awaits its merge counts
        (``accepted_awaiting_merge``); a person's or operator's held acceptance counts once
        the merge is verified and the prerequisite closed.
        With ``for_acceptance`` only a closed, accepted prerequisite counts, as accepting
        the task needs. A prerequisite with a target branch, and every prerequisite in an
        iteration that requires merged prerequisites, needs its merge either way.
        """
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        require_project(self.db, task.project_id)
        edges = (await self.db.scalars(select(DeliveryDependency).where(DeliveryDependency.task_id == task_id)
            .order_by(DeliveryDependency.id))).all()
        iteration = await self.db.get(Iteration, task.iteration_id) if task.iteration_id else None
        strict = bool(iteration and iteration.require_merged_prerequisites)
        repository = iteration.prerequisite_repository if iteration else None
        default_branch = iteration.prerequisite_branch if iteration else None
        if proposed_policy is not None:
            strict = proposed_policy.require_merged_prerequisites
            repository = proposed_policy.prerequisite_repository
            default_branch = proposed_policy.prerequisite_branch
        if strict:
            # Project ordinary links as delivery prerequisites without changing the stored graph.
            represented = {edge.prerequisite_task_id for edge in edges if edge.prerequisite_task_id}
            ordinary = (await self.db.scalars(select(TaskDependency).where(TaskDependency.task_id == task_id)
                .order_by(TaskDependency.id))).all()
            edges = list(edges) + [DeliveryDependency(id=-edge.id, task_id=task_id,
                prerequisite_task_id=edge.depends_on_id) for edge in ordinary if edge.depends_on_id not in represented]
        authority = self.db.info.get("authority")
        result = []
        for edge in edges:
            kind = "task" if edge.prerequisite_task_id else "milestone"
            model = Task if kind == "task" else ProjectMilestone
            target_id = edge.prerequisite_task_id or edge.prerequisite_milestone_id
            target = await self.db.scalar(select(model).where(model.id == target_id))
            if target is not None:
                # Refresh scalar evidence without expiring relationships already used by scheduling.
                await self.db.refresh(target, attribute_names=[column.key for column in model.__mapper__.column_attrs])
            visible = target is not None and (authority is None or authority.allows(target.project_id, "read"))
            if not visible:
                result.append({"id": edge.id, "kind": kind, "ready": False, "reason": "prerequisite_unavailable"})
                continue
            accepted = await self._accepted(kind, target)
            entry = {"id": edge.id, "kind": kind, "target_id": target.id,
                "title": target.title if kind == "task" else target.name,
                "target_branch": edge.target_branch, "merge": None, "hold": None}
            if strict and kind == "milestone":
                entry.update(ready=False, reason="prerequisite_classification_required", hold={
                    "case": "prerequisite_classification_required", "reason": "prerequisite_classification_required",
                    "next_owner": "pm", "next_action": "Review the milestone's delivering tasks and record their delivery prerequisites."})
                result.append(entry)
                continue
            if strict and kind == "task":
                branch = edge.target_branch or default_branch
                decision = await self.strict_delivery_evidence(target, branch, repository)
                entry.update(decision, target_branch=branch)
                result.append(entry)
                continue
            if edge.target_branch is None:
                awaiting = False
                if not accepted and not for_acceptance and kind == "task":
                    from app.services.accepted_prerequisites import awaiting_merge_approval
                    awaiting = await awaiting_merge_approval(self.db, target, for_start=True) is not None
                entry["accepted_awaiting_merge"] = awaiting
                entry.update(ready=accepted or awaiting,
                             reason=None if accepted or awaiting else "prerequisite_acceptance_required")
                if not accepted and kind == "task" and target.status == "closed" and not target.canceled_at and not target.is_summary:
                    action, command = reopen_step(target)
                    entry["hold"] = {"case": "not_accepted", "reason": "prerequisite_acceptance_required",
                                     "next_owner": "pm", "next_action": action, "command": command}
            else:
                merge = await self._merge_evidence(target, edge.target_branch)
                ready = accepted and merge["verified"]
                entry.update(ready=ready, merge=merge)
                if not ready:
                    entry["reason"] = "prerequisite_acceptance_required" if not accepted else "prerequisite_merge_not_observed"
                    entry["hold"] = self._hold(target, edge.target_branch, accepted, merge, entry["reason"])
                else:
                    entry["reason"] = None
            result.append(entry)
        return result

    async def holds(self, task_id):
        """Prerequisites that keep a task from starting, each with its reason and next owner."""
        return [item for item in await self.projection(task_id) if not item["ready"]]

    async def strict_delivery_evidence(self, target, branch, repository=None):
        """Decide one visible leaf's delivery from its current submission and review.

        A missing branch requires a review explicitly naming a submitted non-PR
        artifact in JSON evidence as ``non_pr_deliverable``. Callers must not use
        this decision for a hidden prerequisite.
        """
        from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
        from app.models.identity import Principal, PrincipalProfileLink
        from app.models.task_brief import TaskReviewRecord
        from app.services.review_provenance import worker_submission_receipt
        from app.utils.github_links import GitHubLinkError, parse_github_url
        from app.utils.time import as_utc

        require_project(self.db, target.project_id, "read")

        def hold(reason, owner="pm"):
            return {"ready": False, "reason": reason, "hold": {"case": reason,
                    "reason": reason, "next_owner": owner,
                    "next_action": "Reconcile the current submission, independent acceptance and delivery evidence."}}

        if target.is_summary or not await self._accepted("task", target):
            decision = hold("prerequisite_acceptance_required", "reviewer" if target.status == "resolved" else "pm")
            if not target.is_summary and target.status == "closed" and not target.canceled_at:
                action, command = reopen_step(target, f", and its delivery evidence reconciled on {branch}" if branch else "")
                decision["hold"].update(next_action=action, command=command)
            return decision
        run = await self.db.scalar(select(AgentRun).join(AgentTaskAssignment).where(
            AgentRun.task_id == target.id, AgentRun.status == "succeeded", AgentRun.ended_at.is_not(None),
            AgentRun.claim_generation.is_not(None), AgentTaskAssignment.task_id == target.id,
            AgentTaskAssignment.actor_id == AgentRun.actor_id, AgentTaskAssignment.purpose == "execution",
            AgentTaskAssignment.state == "fulfilled").order_by(AgentRun.ended_at.desc(), AgentRun.id.desc()).limit(1))
        if run is None:
            return hold("submission_evidence_missing")
        receipt = await worker_submission_receipt(self.db, target, run)
        if receipt is None:
            return hold("submission_evidence_missing")
        submitted = receipt[1]["run"]
        reviewer = await self.db.get(Principal, target.accepted_by_principal_id)
        reviewer_profile = await self.db.scalar(select(PrincipalProfileLink.profile_id).where(
            PrincipalProfileLink.principal_id == target.accepted_by_principal_id))
        from app.models.agent import AgentActor
        executor = await self.db.get(AgentActor, run.actor_id)
        reviewer_actor = await self.db.get(AgentActor, reviewer.agent_actor_id) if reviewer and reviewer.agent_actor_id else None
        version = target.version
        preservations = (await self.db.scalars(select(TaskEvent).where(
            TaskEvent.task_id == target.id, TaskEvent.actor_type == "system",
            TaskEvent.event_type == "acceptance_preserved_after_observation").order_by(TaskEvent.id.desc()))).all()
        for event in preservations:
            try:
                preservation = json.loads(event.payload)
                if preservation.get("current_version") == version and preservation.get("previous_version") == version - 1:
                    version -= 1
            except (TypeError, ValueError, AttributeError):
                continue
        review = await self.db.scalar(select(TaskReviewRecord).where(
            TaskReviewRecord.task_id == target.id, TaskReviewRecord.task_version == version,
            TaskReviewRecord.brief_revision == target.brief_revision,
            TaskReviewRecord.artifact_revision == target.artifact_revision,
            TaskReviewRecord.principal_id == target.accepted_by_principal_id,
            TaskReviewRecord.verdict == "accept").order_by(TaskReviewRecord.id.desc()).limit(1))
        if (reviewer is None or executor is None or reviewer.agent_actor_id == run.actor_id
                or (executor.profile_id is not None and reviewer_profile == executor.profile_id)
                or (executor.profile_id is not None and reviewer_actor is not None and reviewer_actor.profile_id == executor.profile_id)
                or review is None or review.kind != "review" or as_utc(review.created_at) < as_utc(run.ended_at)):
            return hold("independent_acceptance_required")
        if not submitted.get("pr_url") and not submitted.get("commit_url"):
            try:
                evidence = json.loads(review.evidence)
                artifact = evidence.get("non_pr_deliverable")
            except (TypeError, ValueError, AttributeError):
                artifact = None
            artifacts = submitted.get("artifact_links") or []
            if (not isinstance(artifacts, list) or not isinstance(artifact, str) or not artifact.strip() or artifact not in artifacts
                    or submitted.get("pr_url") or submitted.get("commit_url")):
                return hold("non_pr_deliverable_evidence_required")
            for url in artifacts:
                try:
                    if parse_github_url(url).github_type in {"pull_request", "commit", "branch"}:
                        return hold("non_pr_deliverable_evidence_required")
                except (GitHubLinkError, TypeError, ValueError):
                    continue
            return {"ready": True, "reason": None, "hold": None, "evidence_kind": "non_pr"}
        if not branch:
            return hold("prerequisite_branch_required")
        if not repository:
            return hold("prerequisite_repository_required")
        try:
            pr = parse_github_url(submitted.get("pr_url"))
            commit = parse_github_url(submitted.get("commit_url"))
            if (pr.github_type != "pull_request" or commit.github_type != "commit"
                    or pr.repo_full_name.casefold() != commit.repo_full_name.casefold()
                    or pr.repo_full_name.casefold() != repository.casefold()):
                return hold("submission_identity_mismatch")
        except (GitHubLinkError, TypeError, ValueError):
            return hold("submission_identity_missing")
        from app.services.github_reconciliation_service import GitHubReconciliationService
        links = await GitHubReconciliationService(self.db)._pull_links(target.id)
        matches = [link for link in links if (link.external_key or "").casefold() == pr.external_key.casefold()
                   and link.url.casefold() == pr.url.casefold()]
        if len(matches) != 1:
            return hold("submission_identity_mismatch")
        link = matches[0]
        from app.services.external_link_service import current_link_observation
        status, meta = current_link_observation(link)
        # Only a provider refresh or webhook writes this observation; editing or
        # rebinding the link clears it, so caller-supplied metadata never qualifies.
        observed = link.github_merge_observation if isinstance(link.github_merge_observation, dict) else {}
        merge_sha = observed.get("merge_commit_sha")
        if (observed.get("external_key") == pr.external_key.casefold() and observed.get("base_ref") == branch
                and isinstance(merge_sha, str) and merge_sha
                and status == "merged" and meta.get("base_ref") == branch
                and meta.get("head_sha") == commit.sha and meta.get("merge_commit_sha") == merge_sha
                and not meta.get("status_refresh_error")):
            # Name the verified merge so a dispatcher can confirm its checkout contains it.
            return {"ready": True, "reason": None, "hold": None, "evidence_kind": "provider_merge",
                    "merge": {"verified": True, "state": "merged_on_target", "target_branch": branch,
                              "repository": pr.repo_full_name, "pr_url": pr.url, "head_sha": commit.sha,
                              "merge_commit_sha": merge_sha}}
        return hold("provider_merge_not_confirmed")

    async def _merge_evidence(self, target, branch):
        """Read stored pull request observations only; this never calls GitHub."""
        from app.services.external_link_service import current_link_observation
        from app.services.github_reconciliation_service import GitHubReconciliationService, pull_merge_matches, pull_state
        pulls = []
        for link in await GitHubReconciliationService(self.db)._pull_links(target.id):
            status, meta = current_link_observation(link)
            pulls.append({"link_id": link.id, "url": link.url, "state": pull_state(status), "target_branch": meta.get("base_ref"),
                "merge_commit_sha": meta.get("merge_commit_sha"), "observed_at": meta.get("observed_at") or meta.get("status_refreshed_at")})
        verified = [pull for pull in pulls if pull_merge_matches(
            pull["state"], pull["target_branch"], pull["merge_commit_sha"], branch)]
        if verified:
            state = "merged_on_target"
        elif not pulls or all(pull["state"] == "unobserved" for pull in pulls):
            state = "not_observed"
        elif any(pull["state"] in {"open", "draft"} for pull in pulls):
            state = "open_pull_request"
        elif any(pull["state"] == "merged" for pull in pulls):
            merged = [pull for pull in pulls if pull["state"] == "merged"]
            # Only a recorded, different base branch is "another branch"; an unrecorded base or a
            # missing merge commit on the target is unknown evidence that GitHub catch-up resolves.
            known_other = [pull for pull in merged if pull["target_branch"] not in (None, branch)]
            state = "merged_on_other_branch" if len(known_other) == len(merged) else "merge_branch_unknown"
        else:
            state = "closed_unmerged"
        return {"state": state, "verified": bool(verified), "target_branch": branch, "pull_requests": pulls}

    @staticmethod
    def _hold(target, branch, accepted, merge, reason):
        """Name who acts next for a prerequisite that needs accepted code on a branch."""
        label = f"task {target.id}"
        state = merge["state"]
        command = None
        if not accepted:
            canceled = getattr(target, "canceled_at", None) is not None
            # A submitted task waits on the independent reviewer. A closed task has no status transitions
            # and verification needs a submitted task, so one whose acceptance no longer matches its
            # version can only be reopened, which is the project manager's audited command.
            postponed = not canceled and target.status == "postponed"
            owner = "pm" if canceled or postponed or target.status == "closed" else "reviewer" if target.status == "resolved" else "worker"
            if canceled:
                action = f"{label} was canceled; record a replacement task for it."
            elif postponed:
                # Postponed work is stopped by a recorded decision; nothing moves until it is reactivated.
                action = (f"Waiting on postponed {label} '{target.title}'. Reactivate it when its reactivation "
                          f"requirements are met; it must then be accepted and merged on {branch}.")
            elif target.status == "closed":
                action, command = reopen_step(target, f", and its code merged on {branch}")
            elif state == "merged_on_target":
                action = f"Code for {label} is merged on {branch}; the independent reviewer must still accept it."
            elif owner == "reviewer":
                action = f"Review and accept {label}; its code must also be merged on {branch}."
            else:
                action = f"Finish and submit {label}; it must then be accepted and merged on {branch}."
            case = "open_pull_request" if state == "open_pull_request" else "not_accepted"
        else:
            owner, case = "pm", state
            action = {
                "open_pull_request": f"Have the accepted pull request for {label} merged into {branch}, then run GitHub catch-up for it.",
                "merged_on_other_branch": f"The pull request for {label} merged into a branch other than {branch}; merge it into {branch} or change the prerequisite branch.",
                "merge_branch_unknown": f"The merge of the pull request for {label} into {branch} is not confirmed (base branch or merge commit not recorded); run GitHub catch-up for {label} to read it.",
                "closed_unmerged": f"The pull request for {label} closed without merging; reopen it or record a replacement task.",
            }.get(state, f"No merge into {branch} is observed for {label}; link its pull request if missing, then run GitHub catch-up.")
        hold = {"case": case, "reason": reason, "next_owner": owner, "next_action": action}
        if command is not None:
            hold["command"] = command
        return hold

    async def _accepted(self, kind, target):
        if kind == "task" and not target.is_summary:
            from app.services.task_review_projection import has_current_acceptance
            return await has_current_acceptance(self.db, target)
        if kind == "milestone" and target.status != "completed":
            return False
        if kind == "task" and target.canceled_at:
            return False
        if kind == "task":
            from app.services.task_service import TaskService
            ids = await TaskService(self.db)._task_subtree_ids(target.id)
            query = select(Task).where(Task.id.in_(ids), Task.is_summary.is_(False))
        else:
            query = select(Task).where(Task.milestone_id == target.id, Task.is_summary.is_(False))
        leaves = (await self.db.scalars(query)).all()
        from app.services.task_replacement_service import delivering_leaves
        # A replaced original's deliverable is counted once, through its replacement; a
        # superseded original counts its successor in its place, wherever that successor lives.
        leaves = await delivering_leaves(self.db, leaves)
        return bool(leaves) and all([await self._accepted("task", leaf) for leaf in leaves])

    async def ready(self, task_id, *, for_acceptance=False):
        """Whether every delivery prerequisite lets the task start, or with ``for_acceptance`` be accepted."""
        return all(item["ready"] for item in await self.projection(task_id, for_acceptance=for_acceptance))

    @atomic_command
    async def add(self, task_id, kind, target_id, expected_version, target_branch=None):
        from app.services.task_service import TaskService
        from app.services.task_brief_service import clear_execution_evidence
        if kind not in {"task", "milestone"}:
            raise ValueError("Use a task or milestone prerequisite")
        if kind == "task" and task_id == target_id:
            raise PlanningConflict("delivery_dependency_cycle", "A task cannot depend on itself.")
        target_branch = self._branch(target_branch, kind)
        await lock_planning(self.db)
        service = TaskService(self.db)
        task = await service.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        require_project(self.db, task.project_id, "edit")
        model = Task if kind == "task" else ProjectMilestone
        target = await self.db.scalar(select(model).where(model.id == target_id))
        if target is None:
            raise NotFoundError("Prerequisite not found or inaccessible")
        require_project(self.db, target.project_id, "read")
        column = DeliveryDependency.prerequisite_task_id if kind == "task" else DeliveryDependency.prerequisite_milestone_id
        existing = await self.db.scalar(select(DeliveryDependency).where(DeliveryDependency.task_id == task_id, column == target_id))
        service.ensure_expected_version(task, expected_version)
        if target_branch is not None and target.is_summary:
            raise ValueError("A target branch applies to a leaf task prerequisite")
        if existing and existing.target_branch == target_branch:
            return await self.projection(task_id)
        if existing:
            await self._change_branch(service, task, existing, kind, target_branch, expected_version)
            return await self.projection(task_id)
        await service.reserve_task_version(task, expected_version)
        await service._require_unclaimed_structure([task.id])
        self.db.add(DeliveryDependency(task_id=task_id, target_branch=target_branch, **{column.key: target_id}))
        self.db.info.setdefault("delivery_changed_nodes", set()).add(("task", task.id))
        clear_execution_evidence(task)
        await self.db.flush()
        await self.validate_cycles()
        return await self.projection(task_id)

    @atomic_command
    async def retarget(self, task_id, edge_id, expected_version, target_branch):
        """Change or clear the branch on which a prerequisite's accepted code must be merged."""
        from app.services.task_service import TaskService
        await lock_planning(self.db)
        service = TaskService(self.db)
        task = await service.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        require_project(self.db, task.project_id, "edit")
        edge = await self.db.scalar(select(DeliveryDependency).where(DeliveryDependency.id == edge_id,
            DeliveryDependency.task_id == task_id))
        if edge is None:
            raise LookupError("Delivery prerequisite not found")
        kind = "task" if edge.prerequisite_task_id else "milestone"
        target_branch = self._branch(target_branch, kind)
        model = Task if kind == "task" else ProjectMilestone
        target = await self.db.scalar(select(model).where(model.id == (edge.prerequisite_task_id or edge.prerequisite_milestone_id)))
        if target is None:
            raise NotFoundError("Prerequisite not found or inaccessible")
        require_project(self.db, target.project_id, "read")
        service.ensure_expected_version(task, expected_version)
        if target_branch is not None and target.is_summary:
            raise ValueError("A target branch applies to a leaf task prerequisite")
        if edge.target_branch != target_branch:
            await self._change_branch(service, task, edge, kind, target_branch, expected_version)
        return await self.projection(task_id)

    async def _change_branch(self, service, task, edge, kind, target_branch, expected_version):
        """Retarget one existing prerequisite, record it on the task timeline and re-evaluate dependents."""
        from app.services.task_brief_service import clear_execution_evidence
        await service.reserve_task_version(task, expected_version)
        await service._require_unclaimed_structure([task.id])
        previous = edge.target_branch
        edge.target_branch = target_branch
        self.db.info.setdefault("delivery_changed_nodes", set()).add(("task", task.id))
        clear_execution_evidence(task)
        await service.record_task_event(task.id, "delivery_prerequisite_retargeted", {
            "delivery_dependency_id": edge.id, "kind": kind,
            "target_id": edge.prerequisite_task_id or edge.prerequisite_milestone_id,
            "previous_target_branch": previous, "target_branch": target_branch})
        await self.db.flush()

    @staticmethod
    def _branch(value, kind):
        if value is None:
            return None
        if kind != "task":
            raise ValueError("A target branch applies only to a task prerequisite")
        from app.utils.github_links import normalize_target_branch
        return normalize_target_branch(value)

    @atomic_command
    async def remove(self, task_id, edge_id, expected_version):
        from app.services.task_service import TaskService
        from app.services.task_brief_service import clear_execution_evidence
        await lock_planning(self.db)
        service = TaskService(self.db)
        task = await service.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        require_project(self.db, task.project_id, "edit")
        service.ensure_expected_version(task, expected_version)
        edge = await self.db.scalar(select(DeliveryDependency).where(DeliveryDependency.id == edge_id, DeliveryDependency.task_id == task_id))
        if edge:
            await service.reserve_task_version(task, expected_version)
            await service._require_unclaimed_structure([task.id])
            await self.db.delete(edge)
            self.db.info.setdefault("delivery_changed_nodes", set()).add(("task", task.id))
            clear_execution_evidence(task)
            await self.db.flush()
        return await self.projection(task_id)

    async def require_unreferenced(self, task_ids=(), milestone_id=None):
        with internal_authority(self.db):
            query = select(DeliveryDependency.id)
            if milestone_id is not None:
                query = query.where(DeliveryDependency.prerequisite_milestone_id == milestone_id)
            else:
                query = query.where(DeliveryDependency.prerequisite_task_id.in_(task_ids), DeliveryDependency.task_id.notin_(task_ids))
            if await self.db.scalar(query.limit(1)) is not None:
                raise PlanningConflict("delivery_dependency_referenced", "Remove incoming delivery dependencies before deleting or moving this work.")
            if task_ids:
                from app.models.task_replacement import TaskReplacement
                linked = await self.db.scalar(select(TaskReplacement.id).where(
                    TaskReplacement.original_task_id.in_(task_ids) | TaskReplacement.replacement_task_id.in_(task_ids)).limit(1))
                if linked is not None:
                    raise PlanningConflict("task_replacement_referenced", "A replacement disposition retains this work for audit.")

    async def reconcile(self):
        nodes = self.db.info.pop("delivery_changed_nodes", set())
        changed_graph = self.db.info.pop("delivery_graph_changed", False)
        changed_scope = self.db.info.pop("delivery_scope_changed", set())
        if changed_scope:
            with internal_authority(self.db):
                linked = await self.db.scalar(select(DeliveryDependency.id).where(or_(
                    DeliveryDependency.task_id.in_(changed_scope), DeliveryDependency.prerequisite_task_id.in_(changed_scope))).limit(1))
            if linked:
                raise PlanningConflict("delivery_dependency_referenced", "Unlink delivery dependencies before changing project scope.")
        with internal_authority(self.db):
            if await self.db.scalar(select(DeliveryDependency.id).limit(1)) is None:
                return
        if changed_graph:
            await self.validate_cycles()
        if not nodes:
            return
        from app.services.task_service import TaskService
        from app.services.task_brief_service import clear_execution_evidence
        from app.services.task_context_revision_service import record_shared_prerequisite_change
        graph = await self.graph()
        reverse = defaultdict(set)
        for source, targets in graph.items():
            for target in targets:
                reverse[target].add(source)
        visited = set(nodes)
        queue = deque(nodes)
        affected = set()
        # The graph is acyclic, so a changed task reached from the reverse edges
        # of another changed node depends on that change. Its own change already
        # reserved its version and decided its evidence, so only a planning-only
        # fence sealed earlier in this command is ended.
        changed_dependents = set()
        while queue:
            for source in reverse[queue.popleft()]:
                if source in nodes:
                    if source[0] == "task":
                        changed_dependents.add(source[1])
                elif source not in visited:
                    visited.add(source)
                    queue.append(source)
                    if source[0] == "task":
                        affected.add(source[1])
        self.db.info["delivery_reconciling"] = True
        try:
            with internal_authority(self.db):
                for task in (await self.db.scalars(select(Task).where(Task.id.in_(affected)).order_by(Task.id))).all():
                    iteration = await self.db.get(Iteration, task.iteration_id) if task.iteration_id else None
                    if iteration and iteration.require_merged_prerequisites:
                        continue
                    await TaskService(self.db).reserve_task_version(task, task.version)
                    record_shared_prerequisite_change(self.db, task)
                    clear_execution_evidence(task)
                    # A changed prerequisite ends any planning-only fence on the dependent.
                    task.execution_planning_window = None
                if changed_dependents:
                    for task in (await self.db.scalars(select(Task).where(Task.id.in_(changed_dependents)))).all():
                        task.execution_planning_window = None
                await self.db.flush()
        finally:
            self.db.info.pop("delivery_reconciling", None)
