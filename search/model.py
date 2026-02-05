"""
Copyright (C) 2026, Peter Hagelund.
"""

from io import StringIO

from sqlalchemy import BindParameter, bindparam, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession


async def search_people(engine: AsyncEngine, criteria: str, search_on_person: bool, search_on_skills: bool) -> tuple[list[dict], str, str]:
    """Searches for people.

    :param engine: The engine.
    :type engine: AsyncEngine
    :param criteria: The search criteria.
    :type criteria: str
    :param search_on_person: Boolean flag indicating whether or not to search on person.
    :type search_on_person: bool
    :param search_on_skills: Boolean flag indicating whether or not to search on skills.
    :type search_on_skills: bool
    :return: The people, SQL, and query plan.
    :rtype: tuple[list[dict], str, str]
    """
    buffer = StringIO()
    buffer.write('SELECT\n')
    match search_on_person, search_on_skills:
        case True, True:
            buffer.write('\tCASE WHEN s1.vectors IS NULL THEN\n')
            buffer.write('\t\tts_rank_cd(p.vector, query)\n')
            buffer.write('\tELSE\n')
            buffer.write('\t\tts_rank_cd(p.vector || s1.vectors, query)\n')
            buffer.write('\tEND AS rank,\n')
        case False, True:
            buffer.write('\tts_rank_cd(s1.vectors, query) AS rank,\n')
        case True, False:
            buffer.write('\tts_rank_cd(p.vector, query) AS rank,\n')
    buffer.write('\tp.id,\n')
    buffer.write('\tp.first_name,\n')
    buffer.write('\tp.last_name,\n')
    buffer.write('\tp.email,\n')
    buffer.write('\tp.job_title,\n')
    buffer.write('\ts1.skills\n')
    buffer.write('FROM\n')
    buffer.write('\tto_tsquery(immutable_unaccent(\'public.unaccent\', :criteria)) as query,\n')
    buffer.write('\tperson AS p\n')
    buffer.write('LEFT JOIN (\n')
    buffer.write('\tSELECT\n')
    buffer.write('\t\tperson_id,\n')
    buffer.write('\t\tstring_agg(value, \', \') AS skills,\n')
    buffer.write('\t\ttsvector_agg(vector) AS vectors\n')
    buffer.write('\tFROM\n')
    buffer.write('\t\tskill AS s0\n')
    buffer.write('\tGROUP BY\n')
    buffer.write('\t\t1\n')
    buffer.write('\t) AS s1 ON s1.person_id = p.id\n')
    buffer.write('WHERE\n')
    match search_on_person, search_on_skills:
        case True, True:
            buffer.write('\t(s1.vectors IS NULL AND p.vector @@ query) OR (s1.vectors IS NOT NULL AND p.vector || s1.vectors @@ query)\n')
        case False, True:
            buffer.write('\ts1.vectors IS NOT NULL AND s1.vectors @@ query\n')
        case True, False:
            buffer.write('\tp.vector @@ query\n')
    buffer.write('ORDER BY rank DESC;\n')
    row_data: list[dict] = []
    async with AsyncSession(engine) as session:
        sql = buffer.getvalue()
        param: BindParameter = bindparam('criteria', criteria)
        statement = text(f'EXPLAIN\n{sql}').bindparams(param)
        buffer = StringIO()
        result = await session.execute(statement)
        for row in result:
            buffer.write(row[0])
            buffer.write('\n')
        plan = buffer.getvalue()
        statement = text(sql).bindparams(param)
        result = await session.execute(statement)
        for row in result:
            row_data.append(
                {
                    'rank': row[0],
                    'id': row[1],
                    'first_name': row[2],
                    'last_name': row[3],
                    'email': row[4],
                    'job_title': row[5],
                    'skills': row[6],
                }
            )
    return (row_data, sql, plan)
