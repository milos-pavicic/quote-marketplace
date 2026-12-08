"""initial schema: users, projects, quotes, user_sessions with all rules as constraints

Revision ID: 0001
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column(
            "role",
            sa.Enum(
                "homeowner",
                "installer",
                name="user_role_valid",
                native_enum=False,
                create_constraint=True,
                length=20,
            ),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("street_address", sa.String(length=200), nullable=False),
        sa.Column("zip_code", sa.String(length=5), nullable=False),
        sa.Column("state", sa.String(length=2), nullable=False),
        sa.Column("monthly_bill", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column(
            "roof_type",
            sa.Enum(
                "asphalt_shingle",
                "metal",
                "tile",
                "flat",
                name="project_roof_type_valid",
                native_enum=False,
                create_constraint=True,
                length=20,
            ),
            nullable=False,
        ),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "open",
                "closed",
                name="project_status_valid",
                native_enum=False,
                create_constraint=True,
                length=20,
            ),
            server_default="open",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("state ~ '^[A-Z]{2}$'", name="project_state_format"),
        sa.CheckConstraint("zip_code ~ '^\\d{5}$'", name="project_zip_code_format"),
        sa.CheckConstraint("monthly_bill > 0", name="project_monthly_bill_positive"),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_projects_owner_id"), "projects", ["owner_id"], unique=False)
    op.create_index("projects_status_state", "projects", ["status", "state"], unique=False)
    op.create_table(
        "user_sessions",
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("token_hash"),
    )
    op.create_index(op.f("ix_user_sessions_user_id"), "user_sessions", ["user_id"], unique=False)
    op.create_table(
        "quotes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("installer_id", sa.Integer(), nullable=False),
        sa.Column("system_size_kw", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("total_price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("panel_manufacturer", sa.String(length=100), nullable=False),
        sa.Column("panel_count", sa.Integer(), nullable=False),
        sa.Column("warranty_years", sa.Integer(), nullable=False),
        sa.Column("annual_production_kwh", sa.Integer(), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "pending",
                "accepted",
                "declined",
                "withdrawn",
                name="quote_status_valid",
                native_enum=False,
                create_constraint=True,
                length=20,
            ),
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("panel_manufacturer <> ''", name="quote_panel_manufacturer_not_empty"),
        sa.CheckConstraint("annual_production_kwh > 0", name="quote_annual_production_positive"),
        sa.CheckConstraint("panel_count > 0", name="quote_panel_count_positive"),
        sa.CheckConstraint("system_size_kw > 0", name="quote_system_size_positive"),
        sa.CheckConstraint("total_price > 0", name="quote_total_price_positive"),
        sa.CheckConstraint("warranty_years > 0", name="quote_warranty_years_positive"),
        sa.ForeignKeyConstraint(
            ["installer_id"],
            ["users.id"],
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_quotes_installer_id"), "quotes", ["installer_id"], unique=False)
    op.create_index(op.f("ix_quotes_project_id"), "quotes", ["project_id"], unique=False)
    op.create_index(
        "one_winner_per_project",
        "quotes",
        ["project_id"],
        unique=True,
        postgresql_where="status = 'accepted'",
    )


def downgrade() -> None:
    # Dropping a table drops its indexes and constraints too.
    op.drop_table("quotes")
    op.drop_table("user_sessions")
    op.drop_table("projects")
    op.drop_table("users")
