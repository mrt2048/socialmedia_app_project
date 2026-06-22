"""add content to posts table

Revision ID: 7274b2edf373
Revises: ffbd63506682
Create Date: 2026-06-21 19:00:28.934974

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7274b2edf373'
down_revision: Union[str, Sequence[str], None] = 'ffbd63506682'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('posts',sa.Column('content',sa.String(),nullable=False))
    pass


def downgrade() -> None:
    op.drop_column('posts','content')
    pass
