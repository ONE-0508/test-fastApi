"""add sku value constraints

Revision ID: b08f11a42f4c
Revises: 92ae6b80efc7
Create Date: 2026-07-15 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b08f11a42f4c"
down_revision: Union[str, Sequence[str], None] = "92ae6b80efc7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add database-level guards for SKU price and stock."""
    op.create_check_constraint(
        "ck_sku_price_non_negative", "sku", "price >= 0"
    )
    op.create_check_constraint(
        "ck_sku_stock_non_negative", "sku", "stock >= 0"
    )


def downgrade() -> None:
    """Remove SKU price and stock guards."""
    op.drop_constraint("ck_sku_stock_non_negative", "sku", type_="check")
    op.drop_constraint("ck_sku_price_non_negative", "sku", type_="check")
