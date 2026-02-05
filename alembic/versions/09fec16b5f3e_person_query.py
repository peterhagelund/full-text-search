"""person query

Revision ID: 09fec16b5f3e
Revises: 86df4b7f0695
Create Date: 2024-01-26 12:39:49.738147

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '09fec16b5f3e'
down_revision: Union[str, None] = '86df4b7f0695'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for column_name in ['first_name', 'last_name', 'job_title']:
        op.execute(f'''CREATE INDEX ix_person_{column_name} ON person USING gin (immutable_unaccent('public.unaccent', {column_name}) gin_trgm_ops);''')


def downgrade() -> None:
    for column_name in ['job_title', 'last_name', 'first_name']:
        op.execute(f'DROP INDEX ix_person_{column_name};')
