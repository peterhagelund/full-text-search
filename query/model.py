"""
Copyright (C) 2026, Peter Hagelund.
"""

from dataclasses import dataclass
from enum import StrEnum
from io import StringIO

from sqlalchemy import BindParameter, bindparam, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession


class Methodology(StrEnum):
    """The query methodology."""

    EXACT = 'EXACT'
    SIMILARITY = 'SIMILARITY'
    LIKE = 'LIKE'


@dataclass()
class QueryOption:
    """The query option."""

    column_name: str
    criteria: str
    methodology: Methodology
    threshold: float
    case_insensitive: bool
    accent_insensitive: bool


def build_predicate(query_option: QueryOption) -> str:
    """Builds and returns the predicate.

    :param query_option: The query option.
    :type query_option: QueryOption
    :return: The predicate.
    :rtype: str
    """
    column = f'p.{query_option.column_name}'
    criteria = f':{query_option.column_name}'
    if query_option.methodology == Methodology.EXACT:
        if query_option.accent_insensitive:
            column = f'immutable_unaccent(\'public.unaccent\', {column})'
            criteria = f'immutable_unaccent(\'public.unaccent\', {criteria})'
        if query_option.case_insensitive:
            column = f'lower({column})'
            criteria = f'lower({criteria})'
        return f'{column} = {criteria}'
    elif query_option.methodology == Methodology.SIMILARITY:
        return f'word_similarity({column}, {criteria}) >= {query_option.threshold}'
    else:
        operator = 'ILIKE' if query_option.case_insensitive else 'LIKE'
        if query_option.accent_insensitive:
            column = f'immutable_unaccent(\'public.unaccent\', {column})'
            criteria = f'immutable_unaccent(\'public.unaccent\', {criteria})'
        return f"{column} {operator} {criteria}"


async def query_people(engine: AsyncEngine, query_options: list[QueryOption]) -> tuple[list[dict], str, str]:
    """Queries the people.

    :param engine: The engine.
    :type engine: AsyncEngine
    :param query_options: The query options.
    :type query_options: list[QueryOption]
    :return: The people, SQL, and query plan.
    :rtype: tuple[list[dict], str, str]
    """
    buffer = StringIO()
    buffer.write('SELECT\n')
    buffer.write('\tp.id,\n')
    buffer.write('\tp.first_name,\n')
    buffer.write('\tp.last_name,\n')
    buffer.write('\tp.email,\n')
    buffer.write('\tp.job_title,\n')
    buffer.write('\ts1.skills\n')
    buffer.write('FROM\n')
    buffer.write('\tperson AS p\n')
    buffer.write('LEFT JOIN (\n')
    buffer.write('\tSELECT\n')
    buffer.write('\t\tperson_id,\n')
    buffer.write('\t\tstring_agg(value, \', \') AS skills\n')
    buffer.write('\tFROM\n')
    buffer.write('\t\tskill AS s0\n')
    buffer.write('\tGROUP BY\n')
    buffer.write('\t\t1\n')
    buffer.write('\t) AS s1 ON s1.person_id = p.id\n')
    bindparams: list[BindParameter] = []
    for query_option in query_options:
        if len(bindparams) == 0:
            buffer.write('WHERE\n')
        else:
            buffer.write('AND\n')
        buffer.write('\t')
        buffer.write(build_predicate(query_option))
        buffer.write('\n')
        bindparams.append(bindparam(query_option.column_name, query_option.criteria))
    row_data: list[dict] = []
    async with AsyncSession(engine) as session:
        sql = buffer.getvalue()
        statement = text(f'EXPLAIN\n{sql}')
        if len(bindparams) > 0:
            statement = statement.bindparams(*bindparams)
        buffer = StringIO()
        result = await session.execute(statement)
        for row in result:
            buffer.write(row[0])
            buffer.write("\n")
        plan = buffer.getvalue()
        statement = text(sql)
        if len(bindparams) > 0:
            statement = statement.bindparams(*bindparams)
        result = await session.execute(statement)
        for row in result:
            row_data.append(
                {
                    'id': row[0],
                    'first_name': row[1],
                    'last_name': row[2],
                    'email': row[3],
                    'job_title': row[4],
                    'skills': row[5],
                }
            )
    return (row_data, sql, plan)
