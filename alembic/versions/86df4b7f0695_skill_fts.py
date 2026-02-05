"""skill fts

Revision ID: 86df4b7f0695
Revises: 54621735bbdf
Create Date: 2024-01-20 12:33:41.553789

"""

from typing import Sequence, Union

from sqlalchemy import Column, Computed

from alembic import op
from helpers.postgres import TSVector

# revision identifiers, used by Alembic.
revision: str = '86df4b7f0695'
down_revision: Union[str, None] = '54621735bbdf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    create_vector_func_sql = '''
        CREATE FUNCTION skill_vector(_v text, _fv text)
            RETURNS tsvector LANGUAGE SQL IMMUTABLE AS $$
            SELECT
                to_tsvector('english', immutable_unaccent('public.unaccent', _v)) ||
                to_tsvector('english', immutable_unaccent('public.unaccent', _fv))
        $$;
    '''
    op.execute(create_vector_func_sql)
    computed_column_sql = 'skill_vector(value, formatted_value)'
    op.add_column('skill', Column('vector', TSVector, Computed(computed_column_sql, persisted=True)))
    op.create_index('ix_skill_vector', 'skill', ['vector'], postgresql_using='gin')
    create_aggregate_sql = '''
        CREATE AGGREGATE tsvector_agg(tsvector) (
	        STYPE = pg_catalog.tsvector,
	        SFUNC = pg_catalog.tsvector_concat,
	        INITCOND = ''
        );
    '''
    op.execute(create_aggregate_sql)


def downgrade() -> None:
    drop_aggregate_sql = '''
        DROP AGGREGATE tsvector_agg(tsvector);
    '''
    op.execute(drop_aggregate_sql)
    op.drop_index('ix_skill_vector')
    op.drop_column('skill', 'vector')
    drop_vector_func_sql = '''
        DROP FUNCTION skill_vector(text, text);
    '''
    op.execute(drop_vector_func_sql)
