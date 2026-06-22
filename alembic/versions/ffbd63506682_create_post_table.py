"""create post table

Revision ID: ffbd63506682
Revises: 
Create Date: 2026-06-21 18:20:49.775683

"""
from typing import Sequence, Union

from alembic import op #op is object for alembic
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ffbd63506682'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None: #runs commands for making changes that you want to do
    op.create_table('posts',sa.Column('id',sa.Integer(),nullable=False,primary_key=True),sa.Column('Title',sa.String(),nullable=False))
    pass


def downgrade() -> None: #runs commands to rollback
    op.drop_table('posts')
    pass
