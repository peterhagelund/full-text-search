"""
Copyright (C) 2026, Peter Hagelund.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from models import Person


async def query_people(engine: AsyncEngine) -> list[dict]:
    """Queries the people.

    :param engine: The engine.
    :type engine: AsyncEngine
    :return: The skills.
    :rtype: list[dict]
    """
    async with AsyncSession(engine) as session:
        result = await session.scalars(select(Person).order_by(Person.last_name, Person.first_name))
        people = result.unique()
        row_data: list[dict] = []
        for person in people:
            row = {
                'id': person.id,
                'first_name': person.first_name,
                'last_name': person.last_name,
                'email': person.email,
                'job_title': person.job_title,
                'skills': ','.join([skill.value for skill in person.skills]),
            }
            row_data.append(row)
        return row_data
