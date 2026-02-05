"""initial db

Revision ID: 22b47eebddf3
Revises:
Create Date: 2024-01-18 14:13:50.346603

"""

from typing import Sequence, Union

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Text

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '22b47eebddf3'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    create_unaccent_extension_sql = '''
        CREATE EXTENSION IF NOT EXISTS unaccent;
    '''
    op.execute(create_unaccent_extension_sql)
    create_pg_trgm_extension_sql = '''
        CREATE EXTENSION IF NOT EXISTS pg_trgm;
    '''
    op.execute(create_pg_trgm_extension_sql)
    create_immutable_unaccent_func_sql = '''
        CREATE FUNCTION immutable_unaccent(regdictionary, text)
            RETURNS text
            LANGUAGE c IMMUTABLE PARALLEL SAFE STRICT AS
            '$libdir/unaccent', 'unaccent_dict';
    '''
    op.execute(create_immutable_unaccent_func_sql)
    op.create_table(
        'person',
        Column('id', Integer, primary_key=True),
        Column('created_at', DateTime, nullable=False),
        Column('updated_at', DateTime, nullable=True),
        Column('first_name', Text, nullable=False),
        Column('last_name', Text, nullable=False),
        Column('email', Text, nullable=False),
        Column('job_title', Text, nullable=False),
    )
    op.create_table(
        'address',
        Column('id', Integer, primary_key=True),
        Column('person_id', Integer, ForeignKey('person.id'), nullable=False),
        Column('created_at', DateTime, nullable=False),
        Column('updated_at', DateTime, nullable=True),
        Column('type', Text, nullable=False),
        Column('street', Text, nullable=False),
        Column('zip', Text, nullable=False),
        Column('city', Text, nullable=False),
        Column('state', Text, nullable=False),
        Column('primary', Boolean, nullable=False),
    )
    op.create_table(
        'phone',
        Column('id', Integer, primary_key=True),
        Column('person_id', Integer, ForeignKey('person.id'), nullable=False),
        Column('created_at', DateTime, nullable=False),
        Column('updated_at', DateTime, nullable=True),
        Column('type', Text, nullable=False),
        Column('number', Text, nullable=False),
        Column('primary', Boolean, nullable=False),
    )
    op.create_table(
        'work_experience',
        Column('id', Integer, primary_key=True),
        Column('person_id', Integer, ForeignKey('person.id'), nullable=False),
        Column('created_at', DateTime, nullable=False),
        Column('updated_at', DateTime, nullable=True),
        Column('employer', Text, nullable=False),
    )
    op.create_table(
        'skill',
        Column('id', Integer, primary_key=True),
        Column('person_id', Integer, ForeignKey('person.id'), nullable=False),
        Column('created_at', DateTime, nullable=False),
        Column('updated_at', DateTime, nullable=True),
        Column('value', Text, nullable=False),
        Column('formatted_value', Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table('skill')
    op.drop_table('work_experience')
    op.drop_table('phone')
    op.drop_table('address')
    op.drop_table('person')
    drop_immutable_unaccent_func_sql = '''
        DROP FUNCTION immutable_unaccent(regdictionary, text);
    '''
    op.execute(drop_immutable_unaccent_func_sql)
    drop_pg_trgm_extension_sql = '''
        DROP EXTENSION IF EXISTS pg_trgm;
    '''
    op.execute(drop_pg_trgm_extension_sql)
    drop_unaccent_extension_sql = '''
        DROP EXTENSION IF EXISTS unaccent;
    '''
    op.execute(drop_unaccent_extension_sql)
