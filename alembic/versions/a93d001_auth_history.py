import sqlalchemy as sa

from alembic import op

revision = "a93d001"
down_revision = "03750bb34607"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    column_names = []
    for column in inspector.get_columns("users"):
        column_names.append(column["name"])
    if "password" in column_names and "hashed_password" not in column_names:
        op.alter_column("users", "password", new_column_name="hashed_password")
    elif "hashed_password" not in column_names or "password" in column_names:
        raise RuntimeError("Unexpected users schema; inspect password columns before migration")
    duplicates = connection.execute(
        sa.text("SELECT lower(email) FROM users GROUP BY lower(email) HAVING count(*) > 1")
    ).first()
    if duplicates is not None:
        raise RuntimeError("Case-insensitive duplicate emails must be resolved before migration")
    connection.execute(sa.text("UPDATE users SET email = lower(email)"))
    op.add_column(
        "users", sa.Column("role", sa.String(20), server_default="client", nullable=False)
    )
    op.create_check_constraint("ck_users_role", "users", "role IN ('client', 'agent', 'admin')")
    op.create_check_constraint(
        "ck_tickets_status", "tickets", "status IN ('open', 'in_progress', 'resolved', 'closed')"
    )
    op.create_check_constraint(
        "ck_tickets_priority", "tickets", "priority IN ('low', 'medium', 'high', 'urgent')"
    )
    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("refresh_token_hash", sa.String(64), unique=True, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"])
    op.create_table(
        "ticket_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "ticket_id",
            sa.Integer(),
            sa.ForeignKey("tickets.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("field", sa.String(30), nullable=False),
        sa.Column("old_value", sa.Text()),
        sa.Column("new_value", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ticket_history_ticket_id", "ticket_history", ["ticket_id"])


def downgrade():
    op.drop_table("ticket_history")
    op.drop_table("auth_sessions")
    op.drop_constraint("ck_tickets_priority", "tickets", type_="check")
    op.drop_constraint("ck_tickets_status", "tickets", type_="check")
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.drop_column("users", "role")
    op.alter_column("users", "hashed_password", new_column_name="password")
