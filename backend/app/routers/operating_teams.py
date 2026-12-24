"""Workspace actor directory and reusable operating teams."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.revision_headers import TRANSITION_CONTEXT
from app.schemas.operating_teams import (
    ActorDirectory, OperatingTeamChange, OperatingTeamCreate, OperatingTeamResponse, TeamTransitionReport,
    TeamMapping, TeamMappingResult,
)
from app.services.operating_teams import OperatingTeamService, actor_directory, list_teams, transition_report
from app.utils.not_found import NotFoundError

router = APIRouter()
Session = Annotated[AsyncSession, Depends(get_db, scope="function")]


@router.get("/actor-directory", response_model=ActorDirectory)
async def directory(db: Session, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100),
                    q: str | None = Query(None, max_length=255), team_id: int | None = Query(None, gt=0)):
    return await actor_directory(db, offset=offset, limit=limit, q=q, team_id=team_id)


@router.get("/operating-teams", response_model=list[OperatingTeamResponse])
async def teams(db: Session):
    return await list_teams(db)


@router.get("/operating-teams/transition", response_model=TeamTransitionReport)
async def coverage(db: Session):
    return await transition_report(db)


@router.post(
    "/operating-teams/transition", response_model=TeamMappingResult, dependencies=[TRANSITION_CONTEXT]
)
async def map_existing(db: Session, data: TeamMapping):
    from app.services.team_transition import TeamTransition
    try:
        return await TeamTransition(db).map_existing(data)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/operating-teams", response_model=OperatingTeamResponse, status_code=201)
async def create_team(db: Session, data: OperatingTeamCreate):
    try:
        return await OperatingTeamService(db).save(data)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.patch("/operating-teams/{team_id}", response_model=OperatingTeamResponse)
async def change_team(db: Session, team_id: int, data: OperatingTeamChange):
    try:
        return await OperatingTeamService(db).save(data, team_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
