"""
Copyright (C) 2026, Peter Hagelund.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from models import Skill


async def query_skills(engine: AsyncEngine) -> list[dict]:
    """Queries the skills.

    :param engine: The engine.
    :type engine: AsyncEngine
    :return: The skills.
    :rtype: list[dict]
    """
    async with AsyncSession(engine) as session:
        result = await session.scalars(select(Skill))
        skills = result.unique()
        row_data: list[dict] = []
        for skill in skills:
            row = {
                'id': skill.id,
                'person_id': skill.person_id,
                'value': skill.value,
            }
            row_data.append(row)
        return row_data
