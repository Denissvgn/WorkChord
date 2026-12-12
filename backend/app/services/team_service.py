"""Team member service with business logic."""

from app.utils.not_found import NotFoundError
from app.authority import internal_authority
from app.authority import AuthorityError
from app.commands import PlanningConflict, atomic_command, commit_or_flush, schedule_input_command
import csv
from datetime import date
from io import StringIO
import math
from typing import Sequence

from uuid import uuid4

from sqlalchemy import select, func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.services.operating_teams import profile_referenced, require_capacity_profile, teams_required
from app.models.identity import CommandAudit
from app.models.team_member import TeamMember, TeamMemberProfile, TeamMemberProfileSkill, Vacation
from app.models.task import Task
from app.models.iteration import Iteration
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.team import (
    TeamMemberCreate,
    TeamMemberProfileCreate,
    TeamMemberProfileSeedKeyBind,
    TeamMemberProfileSkillCreate,
    TeamMemberProfileSkillUpdate,
    TeamMemberProfileUpdate,
    TeamMemberOptionResponse,
    TeamMemberProfileCompact,
    TeamMemberUpdate,
    VacationCreate,
    VacationUpdate,
    VacationImportError,
    VacationImportResponse,
    MemberCapacity,
    MemberWorkload,
)
from app.services.calendar_service import CalendarService
from app.services.profile_merge_service import refuse_merged_profile
from app.sql_semantics import portable_case_insensitive_equal


class TeamService:
    """Service for team member operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _profile_options(self):
        """Return eager loading options for reusable profile responses."""
        return selectinload(TeamMemberProfile.skills)

    def _member_options(self):
        """Return eager loading options for team member responses."""
        return (
            selectinload(TeamMember.vacations),
            selectinload(TeamMember.profile).selectinload(TeamMemberProfile.skills),
        )

    async def _attach_assignee_profiles(self, members: Sequence[TeamMember]) -> None:
        """Give rows whose profile the reader cannot read the part every team reader may see.

        A reader without workspace access reads the team rows of its projects but not their
        profiles. To show an assignee it still needs to know whether the row is an agent and
        whether that agent is connected, so those rows carry the profile's identity and
        assignment facts. Email, headline and skills stay withheld.
        """
        hidden = {member.profile_id for member in members if member.profile_id is not None and member.profile is None}
        if not hidden:
            return
        with internal_authority(self.db):
            rows = (await self.db.execute(
                select(
                    TeamMemberProfile.id,
                    TeamMemberProfile.display_name,
                    TeamMemberProfile.automation_enabled,
                    TeamMemberProfile.profile_kind,
                    TeamMemberProfile.assignment_modes,
                    TeamMemberProfile.agent_connected,
                ).where(TeamMemberProfile.id.in_(hidden))
            )).mappings().all()
        projections = {row["id"]: TeamMemberProfileCompact(**row) for row in rows}
        for member in members:
            if member.profile_id in projections and member.profile is None:
                member.assignee_profile = projections[member.profile_id]

    def _normalize_text_key(self, value: str | None) -> str:
        """Return a lowercase matching key for display names and emails."""
        return " ".join((value or "").strip().lower().split())

    async def _get_profile_by_id(self, profile_id: int) -> TeamMemberProfile | None:
        """Load a reusable profile by id."""
        result = await self.db.execute(
            select(TeamMemberProfile)
            .options(self._profile_options())
            .where(TeamMemberProfile.id == profile_id)
        )
        return result.scalar_one_or_none()

    async def _require_profile_not_assigned_to_iteration(
        self,
        profile_id: int,
        iteration_id: int | None,
        *,
        exclude_member_id: int | None = None,
    ) -> None:
        """Ensure a profile has at most one capacity row in an iteration."""
        if iteration_id is None:
            return

        query = select(TeamMember.id).where(
            TeamMember.profile_id == profile_id,
            TeamMember.iteration_id == iteration_id,
        )
        if exclude_member_id is not None:
            query = query.where(TeamMember.id != exclude_member_id)

        result = await self.db.execute(query)
        if result.scalar_one_or_none() is not None:
            raise ValueError(
                f"Team member profile with id {profile_id} is already assigned to iteration {iteration_id}"
            )

    async def _resolve_profile_for_member(
        self,
        *,
        name: str,
        email: str | None,
        profile_id: int | None,
        create_if_missing: bool = True,
    ) -> TeamMemberProfile | None:
        """Resolve explicit or inferred reusable profile for a team member."""
        if profile_id is not None:
            profile = await self._get_profile_by_id(profile_id)
            if not profile:
                raise NotFoundError(f"Team member profile with id {profile_id} not found")
            refuse_merged_profile(profile)
            return profile

        if await teams_required(self.db):
            if create_if_missing:
                raise ValueError("Select an existing profile ID. Register missing people or agents separately.")
            return None
        normalized_email = self._normalize_text_key(email)
        if normalized_email:
            result = await self.db.execute(
                select(TeamMemberProfile)
                .options(self._profile_options())
                .where(
                    portable_case_insensitive_equal(
                        TeamMemberProfile.email,
                        normalized_email,
                    ),
                    TeamMemberProfile.merged_into_profile_id.is_(None),
                )
                .order_by(TeamMemberProfile.id)
            )
            profile = result.scalars().first()
            if profile:
                return profile

        normalized_name = self._normalize_text_key(name)
        if normalized_name:
            result = await self.db.execute(
                select(TeamMemberProfile)
                .options(self._profile_options())
                .where(TeamMemberProfile.merged_into_profile_id.is_(None))
                .order_by(TeamMemberProfile.id)
            )
            for profile in result.scalars().all():
                if self._normalize_text_key(profile.display_name) == normalized_name:
                    return profile

        if not create_if_missing:
            return None

        profile = TeamMemberProfile(
            display_name=name.strip(),
            email=email.strip() if email else None,
            headline=None,
            summary=None,
            notes=None,
            automation_enabled=True,
        )
        self.db.add(profile)
        await self.db.flush()
        return profile

    async def list_profiles(self) -> Sequence[TeamMemberProfile]:
        """List reusable capability profiles; a merged profile is read by its id only."""
        result = await self.db.execute(
            select(TeamMemberProfile)
            .options(self._profile_options())
            .where(TeamMemberProfile.merged_into_profile_id.is_(None))
            .order_by(TeamMemberProfile.display_name, TeamMemberProfile.id)
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        profiles = list(result.scalars().unique().all())
        if len(profiles) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "team member profile list",
                MAX_BOUNDED_LIST_ITEMS,
            )
        return profiles

    async def get_profile(self, profile_id: int) -> TeamMemberProfile | None:
        """Get a reusable capability profile by id."""
        return await self._get_profile_by_id(profile_id)

    async def create_profile(
        self,
        data: TeamMemberProfileCreate,
        *,
        commit: bool = True,
    ) -> TeamMemberProfile:
        """Create a profile, optionally leaving commit ownership to the caller."""
        profile = TeamMemberProfile(**data.model_dump(exclude={"expected_revisions"}))
        self.db.add(profile)
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(profile)
        return await self._get_profile_by_id(profile.id) or profile

    async def _refuse_person_kind_with_linked_agent(self, profile_id: int) -> None:
        """Refuse making a profile a person's while an agent actor, enabled or not, is linked to it."""
        from app.models.agent import AgentActor

        # The caller may not read agent actors; whether one is linked is read inside the server boundary.
        with self.db.no_autoflush, internal_authority(self.db):
            linked = await self.db.scalar(select(AgentActor.id).where(AgentActor.profile_id == profile_id).limit(1))
        if linked is not None:
            raise PlanningConflict(
                "profile_kind_person_agent_linked",
                "An agent is linked to this profile, so it cannot become a person's profile."
                " Keep it an agent or hybrid profile, or link the agent to another agent or hybrid profile first.",
            )

    @schedule_input_command("profile")
    async def update_profile(
        self,
        profile_id: int,
        data: TeamMemberProfileUpdate,
        *,
        commit: bool = True,
    ) -> TeamMemberProfile | None:
        """Update profile metadata, optionally deferring the commit."""
        profile = await self._get_profile_by_id(profile_id)
        if not profile:
            return None
        refuse_merged_profile(profile)
        if data.profile_kind and data.profile_kind != profile.profile_kind and await profile_referenced(self.db, profile.id):
            raise PlanningConflict("profile_in_team", "Remove this profile from operating teams before changing its kind.")
        if data.profile_kind == "human" and profile.profile_kind != "human":
            await self._refuse_person_kind_with_linked_agent(profile.id)

        for field, value in data.model_dump(exclude_unset=True, exclude={"expected_revisions"}).items():
            setattr(profile, field, value)

        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(profile)
        return await self._get_profile_by_id(profile.id)

    @atomic_command
    async def bind_profile_seed_key(
        self,
        profile_id: int,
        data: TeamMemberProfileSeedKeyBind,
        *,
        commit: bool = True,
    ) -> TeamMemberProfile | None:
        """Bind a seed key once to an existing unkeyed profile, in place.

        The profile row keeps its id, so capacity, availability, assignments and
        history links stay attached. A seed key is not a scheduling input, so no
        planning revision or task version advances. Agent credentials are refused
        in every mode; only the operator or a trusted-local person may bind.
        """
        authority = self.db.info.get("authority")
        if authority is not None and (
            authority.kind == "agent" or not (authority.operator or authority.is_local_person)
        ):
            raise AuthorityError(
                "operator_required", "Workspace operator permission is required."
            )
        profile = await self._get_profile_by_id(profile_id)
        if not profile:
            return None
        refuse_merged_profile(profile)
        if profile.seed_key is not None:
            raise PlanningConflict(
                "profile_seed_key_already_bound",
                "This profile already has a seed key and it cannot be changed.",
            )
        taken = await self.db.scalar(
            select(TeamMemberProfile.id).where(TeamMemberProfile.seed_key == data.seed_key)
        )
        if taken is not None:
            raise PlanningConflict(
                "profile_seed_key_in_use",
                "Another profile already uses this seed key.",
            )
        try:
            # Conditional write: a binding committed by another session since the
            # profile was loaded is never overwritten.
            bound = await self.db.execute(
                update(TeamMemberProfile)
                .where(TeamMemberProfile.id == profile_id, TeamMemberProfile.seed_key.is_(None))
                .values(seed_key=data.seed_key)
                .execution_options(synchronize_session=False)
            )
            if bound.rowcount != 1:
                raise PlanningConflict(
                    "profile_seed_key_already_bound",
                    "This profile already has a seed key and it cannot be changed.",
                )
            self.db.add(CommandAudit(
                principal_id=getattr(authority, "principal_id", None),
                action="team_member_profile_seed_key_bound",
                source=getattr(authority, "source", None) or "operator",
                correlation_id=getattr(authority, "correlation_id", None) or uuid4().hex,
                reason=data.reason,
                details={"profile_id": profile_id, "seed_key": data.seed_key},
            ))
            if commit:
                await commit_or_flush(self.db)
            else:
                await self.db.flush()
        except IntegrityError as error:
            raise PlanningConflict(
                "profile_seed_key_in_use",
                "Another profile already uses this seed key.",
            ) from error
        await self.db.refresh(profile)
        return await self._get_profile_by_id(profile.id)

    @schedule_input_command("profile")
    async def delete_profile(self, profile_id: int, *, expected_revisions: dict[int, int] | None = None) -> bool:
        """Delete a reusable profile and detach linked team members."""
        profile = await self._get_profile_by_id(profile_id)
        if not profile:
            return False

        from app.models.capacity import ProfileAbsence
        from app.authority import internal_authority
        from app.commands import PlanningConflict
        with internal_authority(self.db):
            retained = await self.db.scalar(select(ProfileAbsence.id).where(ProfileAbsence.profile_id == profile_id).limit(1))
            merged_here = await self.db.scalar(select(TeamMemberProfile.id).where(
                TeamMemberProfile.merged_into_profile_id == profile_id).limit(1))
        if await profile_referenced(self.db, profile_id):
            raise PlanningConflict("profile_in_team", "Remove this profile from operating teams before deleting it.")
        if retained is not None:
            raise PlanningConflict("availability_history_retained", "This profile has retained absence history and cannot be deleted.")
        if profile.merged_into_profile_id is not None or merged_here is not None:
            # A merged profile keeps old references resolving to the profile it was merged into.
            raise PlanningConflict("profile_merge_history_retained",
                                   "This profile is part of a profile merge, so it is kept and cannot be deleted.")
        await self.db.delete(profile)
        await commit_or_flush(self.db)
        return True

    @schedule_input_command("profile")
    async def add_profile_skill(
        self,
        profile_id: int,
        data: TeamMemberProfileSkillCreate,
    ) -> TeamMemberProfileSkill | None:
        """Add a skill or weakness to a profile."""
        profile = await self._get_profile_by_id(profile_id)
        if not profile:
            return None

        skill = TeamMemberProfileSkill(profile_id=profile_id, **data.model_dump(exclude={"expected_revisions"}))
        self.db.add(skill)
        await commit_or_flush(self.db)
        await self.db.refresh(skill)
        return skill

    @schedule_input_command("profile")
    async def update_profile_skill(
        self,
        profile_id: int,
        skill_id: int,
        data: TeamMemberProfileSkillUpdate,
    ) -> TeamMemberProfileSkill | None:
        """Update a profile skill or weakness."""
        result = await self.db.execute(
            select(TeamMemberProfileSkill).where(
                TeamMemberProfileSkill.id == skill_id,
                TeamMemberProfileSkill.profile_id == profile_id,
            )
        )
        skill = result.scalar_one_or_none()
        if not skill:
            return None

        for field, value in data.model_dump(exclude_unset=True, exclude={"expected_revisions"}).items():
            setattr(skill, field, value)

        await commit_or_flush(self.db)
        await self.db.refresh(skill)
        return skill

    @schedule_input_command("profile")
    async def delete_profile_skill(self, profile_id: int, skill_id: int) -> bool:
        """Delete one profile skill or weakness."""
        result = await self.db.execute(
            select(TeamMemberProfileSkill).where(
                TeamMemberProfileSkill.id == skill_id,
                TeamMemberProfileSkill.profile_id == profile_id,
            )
        )
        skill = result.scalar_one_or_none()
        if not skill:
            return False

        await self.db.delete(skill)
        await commit_or_flush(self.db)
        return True

    async def attach_active_adjustments(self, members: Sequence[TeamMember]) -> None:
        """Give each row its dated adjustments that are not withdrawn, read under the caller's authority."""
        from app.services.capacity_adjustments import active_adjustment_responses
        found = await active_adjustment_responses(self.db, [member.id for member in members])
        for member in members:
            member.active_adjustments = found.get(member.id, [])

    async def get_by_iteration(self, iteration_id: int) -> Sequence[TeamMember]:
        """Get all team members for an iteration."""
        result = await self.db.execute(
            select(TeamMember)
            .options(*self._member_options())
            .where(TeamMember.iteration_id == iteration_id)
            .order_by(TeamMember.name.asc(), TeamMember.id.asc())
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        members = list(result.scalars().all())
        if len(members) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "iteration team member list",
                MAX_BOUNDED_LIST_ITEMS,
            )
        await self._attach_assignee_profiles(members)
        return members

    async def get_all_unique_members(self) -> list[dict]:
        """Get unique members by name across all iterations (for reuse)."""
        result = await self.db.execute(
            select(TeamMember.name, TeamMember.position)
            .distinct(TeamMember.name)
            .order_by(TeamMember.name.asc(), TeamMember.position.asc(), TeamMember.id.asc())
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        rows = result.all()
        if len(rows) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "unique employee list",
                MAX_BOUNDED_LIST_ITEMS,
            )
        return [{"name": row[0], "position": row[1]} for row in rows]

    async def list_member_options(self) -> list[TeamMemberOptionResponse]:
        """List all team members with enough context for owner selectors."""
        result = await self.db.execute(
            select(TeamMember)
            .options(selectinload(TeamMember.iteration))
            .order_by(
                TeamMember.name,
                TeamMember.position,
                TeamMember.iteration_id,
                TeamMember.id,
            )
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        members = list(result.scalars().unique().all())
        if len(members) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "team member option list",
                MAX_BOUNDED_LIST_ITEMS,
            )
        return [
            TeamMemberOptionResponse.model_validate(member)
            for member in members
        ]

    async def get_by_id(self, member_id: int, *, load_tasks: bool = True) -> TeamMember | None:
        """Get team member by ID."""
        result = await self.db.execute(
            select(TeamMember)
            .options(
                *self._member_options(),
                *([selectinload(TeamMember.tasks)] if load_tasks else []),
                selectinload(TeamMember.iteration).selectinload(Iteration.calendar)
            )
            .where(TeamMember.id == member_id)
        )
        member = result.scalar_one_or_none()
        if member is not None:
            await self._attach_assignee_profiles([member])
        return member

    @schedule_input_command("member")
    async def create(
        self,
        iteration_id: int,
        data: TeamMemberCreate,
        *,
        commit: bool = True,
    ) -> TeamMember:
        """Create a team member, optionally leaving commit ownership to the caller."""
        await require_capacity_profile(self.db, iteration_id, data.profile_id, data.agent_id)
        profile = await self._resolve_profile_for_member(
            name=data.name,
            email=data.email,
            profile_id=data.profile_id,
            create_if_missing=True,
        )
        if profile is not None:
            await self._require_profile_not_assigned_to_iteration(profile.id, iteration_id)

        member = TeamMember(
            iteration_id=iteration_id,
            name=profile.display_name if profile and data.profile_id is not None else data.name,
            position=data.position,
            email=profile.email if profile and data.profile_id is not None else data.email,
            profile_id=profile.id if profile else None,
            availability_percent=data.availability_percent,
            professionalism_coefficient=data.professionalism_coefficient,
            operational_utilization=data.operational_utilization,
        )
        self.db.add(member)
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(member)
        return member

    @schedule_input_command("member")
    async def update(
        self,
        member_id: int,
        data: TeamMemberUpdate,
        *,
        commit: bool = True,
    ) -> TeamMember | None:
        """Update a team member, optionally leaving commit ownership to the caller."""
        member = await self.get_by_id(member_id)
        if not member:
            return None

        update_data = data.model_dump(exclude_unset=True, exclude={"expected_revisions"})
        profile_id = update_data.get("profile_id", member.profile_id)
        await require_capacity_profile(self.db, member.iteration_id, profile_id, update_data.pop("agent_id", None))
        if await teams_required(self.db):
            if member.profile_id != profile_id and member.tasks:
                raise ValueError("Reassign tasks before changing the profile of this capacity row.")
            if {"name", "email"} & update_data.keys():
                # Keep the canonical directory identity when editing percentages.
                update_data["profile_id"] = profile_id
        if "profile_id" in update_data:
            await self.detach_absence_adapters(member, update_data["profile_id"])
        if "profile_id" in update_data and update_data["profile_id"] is not None:
            profile = await self._get_profile_by_id(update_data["profile_id"])
            if not profile:
                raise NotFoundError(f"Team member profile with id {update_data['profile_id']} not found")
            refuse_merged_profile(profile)
            await self._require_profile_not_assigned_to_iteration(
                profile.id,
                member.iteration_id,
                exclude_member_id=member.id,
            )
            update_data["name"] = profile.display_name
            update_data["email"] = profile.email

        for field, value in update_data.items():
            setattr(member, field, value)

        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(member)
        return await self.get_by_id(member_id)

    async def detach_absence_adapters(self, member, next_profile_id):
        """Allocation identity changes must not expose another person's absence adapters."""
        if member.profile_id == next_profile_id:
            return
        from app.commands import PlanningConflict
        await self.db.refresh(member, ["vacations"])
        if any(vacation.profile_absence_id is None for vacation in member.vacations):
            raise PlanningConflict("absence_reconciliation_required", "Reconcile legacy allocation absences before changing this person's profile.")
        member.vacations.clear()

    @schedule_input_command("member_removal")
    async def delete(self, member_id: int, *, unused_only: bool = False) -> bool:
        """Remove an allocation under its planning reservation and optional unused precondition."""
        member = await self.get_by_id(member_id)
        if not member:
            return False

        from app.services.capacity_transfers import refuse_removing_transfer_row
        await refuse_removing_transfer_row(self.db, member_id)
        await self.db.delete(member)
        await commit_or_flush(self.db)
        return True

    @schedule_input_command("member")
    async def add_vacation(
        self,
        member_id: int,
        data: VacationCreate,
        *,
        commit: bool = True,
    ) -> Vacation | None:
        """Add a vacation, optionally leaving commit ownership to the caller."""
        member = await self.get_by_id(member_id)
        if not member:
            return None

        vacation = Vacation(
            team_member_id=member_id,
            start_date=data.start_date,
            end_date=data.end_date,
        )
        if member.profile_id is not None:
            from app.services.capacity_service import CapacityService
            absence = await CapacityService(self.db).save_absence(member.profile_id, data.start_date, data.end_date)
            vacation.profile_absence_id = absence.id
        self.db.add(vacation)
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(vacation)
        if vacation.profile_absence_id is not None:
            from app.authority import internal_authority
            from app.models.capacity import ProfileAbsence
            with internal_authority(self.db):
                absence = await self.db.get(ProfileAbsence, vacation.profile_absence_id)
                absence.provenance = [*absence.provenance, {"legacy_vacation_ids": [vacation.id]}]
                await self.db.flush()
        return vacation

    @schedule_input_command("member")
    async def update_vacation(
        self,
        vacation_id: int,
        data: VacationUpdate,
        *,
        commit: bool = True,
    ) -> Vacation | None:
        """Update a vacation period, optionally leaving commit ownership to the caller."""
        result = await self.db.execute(
            select(Vacation).where(Vacation.id == vacation_id)
        )
        vacation = result.scalar_one_or_none()
        if vacation is None:
            return None

        updates = data.model_dump(exclude_unset=True, exclude={"expected_revisions"})
        next_start = updates.get("start_date", vacation.start_date)
        next_end = updates.get("end_date", vacation.end_date)
        if next_start > next_end:
            raise ValueError("start_date must be before or equal to end_date")
        if vacation.profile_absence_id is not None:
            from app.models.capacity import ProfileAbsence
            from app.services.capacity_service import CapacityService
            from app.authority import internal_authority
            with internal_authority(self.db):
                absence = await self.db.get(ProfileAbsence, vacation.profile_absence_id)
            await CapacityService(self.db).save_absence(absence.profile_id, next_start, next_end,
                absence_id=absence.id, expected_version=absence.version)
        for field, value in updates.items():
            setattr(vacation, field, value)

        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(vacation)
        return vacation

    @schedule_input_command("member")
    async def delete_vacation(self, vacation_id: int) -> bool:
        """Delete a vacation."""
        result = await self.db.execute(
            select(Vacation).where(Vacation.id == vacation_id)
        )
        vacation = result.scalar_one_or_none()
        if not vacation:
            return False

        if vacation.profile_absence_id is not None:
            from app.models.capacity import ProfileAbsence
            from app.services.capacity_service import CapacityService
            from app.authority import internal_authority
            with internal_authority(self.db):
                absence = await self.db.get(ProfileAbsence, vacation.profile_absence_id)
            await CapacityService(self.db).save_absence(absence.profile_id, absence.start_date, absence.end_date,
                absence_id=absence.id, expected_version=absence.version, deleted=True)
        await self.db.delete(vacation)
        await commit_or_flush(self.db)
        return True

    @schedule_input_command("member")
    async def import_vacations(self, iteration_id: int, csv_text: str) -> VacationImportResponse:
        """Import vacation ranges for iteration team members from CSV text."""
        if not csv_text.strip():
            raise ValueError("csv_text is required")

        reader = csv.DictReader(StringIO(csv_text))
        required_fields = {"start_date", "end_date"}
        fieldnames = {field.strip() for field in (reader.fieldnames or [])}
        if not required_fields.issubset(fieldnames) or not ({"member_id", "email"} & fieldnames):
            raise ValueError("CSV must include member_id or email plus start_date and end_date columns")

        result = await self.db.execute(
            select(TeamMember)
            .options(selectinload(TeamMember.vacations))
            .where(TeamMember.iteration_id == iteration_id)
            .order_by(TeamMember.id)
        )
        members = result.scalars().unique().all()
        members_by_id = {member.id: member for member in members}
        members_by_email: dict[str, list[TeamMember]] = {}
        for member in members:
            key = self._normalize_text_key(member.email)
            if key:
                members_by_email.setdefault(key, []).append(member)

        imported: list[Vacation] = []
        errors: list[VacationImportError] = []
        skipped_count = 0

        for row_number, row in enumerate(reader, start=2):
            member: TeamMember | None = None
            raw_member_id = (row.get("member_id") or "").strip()
            raw_email = (row.get("email") or "").strip()

            if raw_member_id:
                try:
                    member = members_by_id.get(int(raw_member_id))
                except ValueError:
                    errors.append(VacationImportError(row=row_number, message=f"Invalid member_id '{raw_member_id}'"))
                    continue
                if not member:
                    errors.append(VacationImportError(row=row_number, message=f"Unknown member_id '{raw_member_id}'"))
                    continue
            elif raw_email:
                matches = members_by_email.get(self._normalize_text_key(raw_email), [])
                if len(matches) == 1:
                    member = matches[0]
                elif len(matches) > 1:
                    errors.append(VacationImportError(row=row_number, message=f"Email '{raw_email}' matches multiple members"))
                    continue
                else:
                    errors.append(VacationImportError(row=row_number, message=f"Unknown email '{raw_email}'"))
                    continue
            else:
                errors.append(VacationImportError(row=row_number, message="Missing member_id or email"))
                continue

            raw_start = (row.get("start_date") or "").strip()
            raw_end = (row.get("end_date") or "").strip()
            try:
                start_date = date.fromisoformat(raw_start)
                end_date = date.fromisoformat(raw_end)
            except ValueError:
                errors.append(VacationImportError(row=row_number, message="Invalid start_date or end_date"))
                continue
            if start_date > end_date:
                errors.append(VacationImportError(row=row_number, message="start_date must be before or equal to end_date"))
                continue

            exists = any(
                vacation.start_date == start_date and vacation.end_date == end_date
                for vacation in member.vacations
            )
            if exists:
                skipped_count += 1
                continue

            vacation = await self.add_vacation(member.id, VacationCreate(start_date=start_date, end_date=end_date), commit=False)
            member.vacations.append(vacation)
            imported.append(vacation)

        await commit_or_flush(self.db)
        for vacation in imported:
            await self.db.refresh(vacation)

        return VacationImportResponse(
            imported_count=len(imported),
            skipped_count=skipped_count + len(errors),
            errors=errors,
            vacations=imported,
        )

    async def calculate_capacity(self, member_id: int) -> MemberCapacity | None:
        """Calculate capacity for a team member."""
        member = await self.get_by_id(member_id, load_tasks=False)
        if not member or not member.iteration:
            return None

        from app.services.capacity_service import CapacityService
        capacity_service = CapacityService(self.db)
        coverage = await capacity_service.coverage_for(member)
        calendar_source, calendar_uncertain = await capacity_service.calendar_status(member)
        working = CalendarService(self.db).get_working_dates(
            coverage, member.iteration.start_date, member.iteration.capacity_end_date)
        ranges = await capacity_service.absence_ranges(member)
        absent = {day for day in working if any(start <= day <= end for start, end in ranges)}
        from app.services.capacity_adjustments import load_dated_availability
        dated = await load_dated_availability(self.db, [member.id])
        if dated.has_adjustments(member.id):
            # A dated adjustment replaces the row's percentage on its own dates only.
            present = [day for day in working if day not in absent]
            available_days = sum(dated.percent(member, day) for day in present) / 100
            hours = sum(coverage.hours(day) * dated.percent(member, day) for day in present) / 100
            hours *= (1 - member.operational_utilization / 100) * member.professionalism_coefficient
        else:
            available_days = (len(working) - len(absent)) * member.availability_percent / 100
            hours = sum(coverage.hours(day) for day in working if day not in absent)
            hours *= member.availability_percent / 100 * (1 - member.operational_utilization / 100) * member.professionalism_coefficient
        effective_days = available_days * (1 - member.operational_utilization / 100)
        adjusted_days = effective_days * member.professionalism_coefficient
        end = member.iteration.capacity_end_date
        missing_years = coverage.missing_years(member.iteration.start_date, end) if member.iteration.start_date <= end else []
        return MemberCapacity(team_member_id=member_id, working_days=len(working),
            vacation_days=len(absent), available_days=round(available_days, 2),
            effective_days=round(effective_days, 2), adjusted_days=round(adjusted_days, 2),
            hours=round(hours, 2), calendar_source=calendar_source, calendar_uncertain=calendar_uncertain, timezone=coverage.primary.timezone,
            missing_calendar_years=missing_years, outside_calendar_year=bool(missing_years))

    async def get_workload(self, member_id: int) -> MemberWorkload | None:
        """Get workload information for a team member."""
        member = await self.get_by_id(member_id, load_tasks=False)
        if not member:
            return None

        capacity = await self.calculate_capacity(member_id)
        if not capacity:
            return None

        from app.services.capacity_service import CapacityService
        calendar = await CapacityService(self.db).calendar_for(member)
        if calendar.nominal_day_hours is None or not math.isfinite(calendar.nominal_day_hours) or calendar.nominal_day_hours <= 0:
            from app.commands import PlanningConflict
            raise PlanningConflict("calendar_nominal_hours_invalid", "Workload day equivalents require a positive normal day length.")
        from app.services.work_metrics import CURRENT_EFFORT_EXCLUDED_STATUSES, included_work_ids
        included = await included_work_ids(self.db, {member.iteration_id})
        allocated_hours = await self.db.scalar(select(func.coalesce(func.sum(Task.effort_hours), 0)).where(
            Task.assignee_id == member_id, Task.id.in_(included), Task.status.notin_(CURRENT_EFFORT_EXCLUDED_STATUSES)))
        allocated_days = allocated_hours / calendar.nominal_day_hours
        capacity_days = capacity.hours / calendar.nominal_day_hours
        free_days = capacity_days - allocated_days

        # Determine workload status
        if free_days >= 0:
            status = "green"
        elif capacity_days > 0 and abs(free_days) / capacity_days < 0.05:
            status = "yellow"
        else:
            status = "red"

        workload_percent = (allocated_days / capacity_days * 100) if capacity_days > 0 else 0

        return MemberWorkload(
            team_member_id=member_id,
            name=member.name,
            missing_calendar_years=capacity.missing_calendar_years,
            calendar_uncertain=capacity.calendar_uncertain,
            capacity_days=capacity_days,
            allocated_days=round(allocated_days, 2),
            free_days=round(free_days, 2),
            workload_status=status,
            workload_percent=round(workload_percent, 1),
            capacity_hours=round(capacity.hours, 2),
            allocated_hours=round(float(allocated_hours), 2),
            free_hours=round(capacity.hours - float(allocated_hours), 2),
            nominal_day_hours=calendar.nominal_day_hours,
        )

    @schedule_input_command("member")
    async def import_members(
        self,
        iteration_id: int,
        text: str,
        *, profile_ids: list[int] | None = None, agent_ids: list[int | None] | None = None,
        expected_revisions: dict[int, int] | None = None,
    ) -> list[TeamMember]:
        """
        Import multiple team members from text format.

        Format:
        -- "John Doe" Developer 100 1.0 20
        -- "Jane Smith" Designer 80 1.2 15

        Returns list of created team members.
        """
        from app.utils.import_parser import parse_team_members_text

        parsed_members = parse_team_members_text(text)
        created_members: list[TeamMember] = []

        if profile_ids is not None and len(profile_ids) != len(parsed_members):
            raise ValueError("Map each imported row to exactly one existing profile ID.")
        if agent_ids is not None and len(agent_ids) != len(parsed_members):
            raise ValueError("Provide one agent ID or null per imported row.")
        for index, parsed in enumerate(parsed_members):
            profile_id = profile_ids[index] if profile_ids is not None else None
            await require_capacity_profile(self.db, iteration_id, profile_id, agent_ids[index] if agent_ids else None)
            profile = await self._resolve_profile_for_member(
                name=parsed.name,
                email=None,
                profile_id=profile_id,
                create_if_missing=True,
            )
            if profile is not None:
                await self._require_profile_not_assigned_to_iteration(profile.id, iteration_id)
            member = TeamMember(
                iteration_id=iteration_id,
                name=profile.display_name if profile_id else parsed.name,
                email=profile.email if profile_id else None,
                position=parsed.position,
                profile_id=profile.id if profile else None,
                availability_percent=parsed.availability_percent,
                professionalism_coefficient=parsed.professionalism_coefficient,
                operational_utilization=parsed.operational_utilization,
            )
            self.db.add(member)
            created_members.append(member)

        await commit_or_flush(self.db)

        # Refresh all members to get IDs
        for member in created_members:
            await self.db.refresh(member)

        return created_members
