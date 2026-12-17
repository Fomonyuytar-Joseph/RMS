"""user_roles constraints

Revision ID: 5f13048dc1cf
Revises: f684fe1d662d
Create Date: 2026-12-17 10:48:31.115700

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5f13048dc1cf'
down_revision: Union[str, Sequence[str], None] = 'f684fe1d662d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_user_roles_scope_type", "user_roles",
        "scope_type IN ('DEPARTMENT', 'FACULTY')",
    )
    op.create_check_constraint(
        "ck_user_roles_scope_matches_type", "user_roles",
        "(scope_type = 'DEPARTMENT' AND scope_id IS NOT NULL) "
        "OR (scope_type = 'FACULTY' AND scope_id IS NULL)",
    )
    op.create_index(
        "uq_user_roles_department", "user_roles", ["user_id", "role_id", "scope_id"],
        unique=True, postgresql_where=sa.text("scope_id IS NOT NULL"),
    )
    op.create_index(
        "uq_user_roles_faculty", "user_roles", ["user_id", "role_id"],
        unique=True, postgresql_where=sa.text("scope_id IS NULL"),
    )
    """Upgrade schema."""
    pass


def downgrade() -> None:
    op.drop_index("uq_user_roles_faculty", table_name="user_roles")
    op.drop_index("uq_user_roles_department", table_name="user_roles")
    op.drop_constraint("ck_user_roles_scope_matches_type",
                       "user_roles", type_="check")
    op.drop_constraint("ck_user_roles_scope_type", "user_roles", type_="check")
    """Downgrade schema."""
    pass
