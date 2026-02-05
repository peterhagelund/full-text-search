"""person fts

Revision ID: 54621735bbdf
Revises: 22b47eebddf3
Create Date: 2024-01-19 16:23:10.485397

"""

from typing import Sequence, Union

from sqlalchemy import Column, Computed

from alembic import op
from helpers.postgres import TSVector

# revision identifiers, used by Alembic.
revision: str = '54621735bbdf'
down_revision: Union[str, None] = '22b47eebddf3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    create_vector_func_sql = '''
        CREATE FUNCTION person_vector(_fn text, _ln text, _jt text)
            RETURNS tsvector LANGUAGE SQL IMMUTABLE AS $$
            SELECT
                to_tsvector('english', immutable_unaccent('public.unaccent', _fn)) ||
                to_tsvector('english', immutable_unaccent('public.unaccent', _ln)) ||
                to_tsvector('english', immutable_unaccent('public.unaccent', _jt))
        $$;
    '''
    op.execute(create_vector_func_sql)
    computed_column_sql = 'person_vector(first_name, last_name, job_title)'
    op.add_column('person', Column('vector', TSVector, Computed(computed_column_sql, persisted=True)))
    op.create_index('ix_person_vector', 'person', ['vector'], postgresql_using='gin')


def downgrade() -> None:
    op.drop_index('ix_person_vector')
    op.drop_column('person', 'vector')
    drop_vector_func_sql = '''
        DROP FUNCTION person_vector(text, text, text);
    '''
    op.execute(drop_vector_func_sql)
