"""Create member and verification_code tables

Revision ID: 001
Revises: 
Create Date: 2025-10-18

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create member table
    op.create_table(
        'member',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('taiwan_id', sa.String(10), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('taiwan_id'),
    )
    op.create_index('ix_member_taiwan_id', 'member', ['taiwan_id'])
    op.create_index('ix_member_email', 'member', ['email'])
    op.create_index('ix_member_is_verified', 'member', ['is_verified'])
    
    # Create verification_code table
    op.create_table(
        'verification_code',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('member_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(6), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column('is_used', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('used_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['member_id'], ['member.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_verification_code_member_id', 'verification_code', ['member_id'])
    op.create_index('ix_verification_code_code', 'verification_code', ['code'])
    op.create_index('ix_verification_code_created_at', 'verification_code', ['created_at'])


def downgrade():
    op.drop_table('verification_code')
    op.drop_table('member')
