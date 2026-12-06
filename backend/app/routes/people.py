"""Personen aus Discord-Aufnahmen: Discord-User-ID → echter Name und Spitznamen (siehe people.py)."""

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..jobs import JobManager
from .deps import get_jobs

router = APIRouter(prefix="/api/people", tags=["people"])

Jobs = Annotated[JobManager, Depends(get_jobs)]


class PersonUpdate(BaseModel):
    name: str = Field("", max_length=80)
    nicknames: list[str] = Field(default_factory=list, max_length=10)


class ApplyRequest(BaseModel):
    summarize: bool = False


@router.get("")
async def list_people(jobs: Jobs):
    return [asdict(p) for p in jobs.people.list()]


@router.put("/{discord_id}")
async def update_person(jobs: Jobs, discord_id: str, body: PersonUpdate):
    return asdict(jobs.people.update(discord_id, name=body.name, nicknames=body.nicknames))


@router.delete("/{discord_id}", status_code=204)
async def delete_person(jobs: Jobs, discord_id: str):
    jobs.people.delete(discord_id)


@router.post("/apply")
async def apply_people(jobs: Jobs, body: ApplyRequest):
    """Hinterlegte Namen auf vorhandene Discord-Aufnahmen übertragen."""
    return await jobs.apply_people(summarize=body.summarize)
