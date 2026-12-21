"""Initial Swasthya Telangana schema with pgvector and PostGIS.

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-12-12
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector
from geoalchemy2 import Geography

revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    op.create_table(
        "districts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False, unique=True),
        sa.Column("normalized_name", sa.String(120), nullable=False, unique=True),
        sa.Column("code", sa.String(20), nullable=True, unique=True),
        sa.Column("headquarters", sa.String(120), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "schemes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(80), nullable=False, unique=True),
        sa.Column("code", sa.String(40), nullable=False, unique=True),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("full_name", sa.String(300), nullable=False),
        sa.Column("administering_body", sa.String(250), nullable=False),
        sa.Column("coverage_limit", sa.String(180), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("eligibility_summary", sa.Text(), nullable=False),
        sa.Column("benefits_summary", sa.Text(), nullable=False),
        sa.Column("coverage_details", sa.Text(), nullable=False),
        sa.Column("exclusions", sa.Text(), nullable=False),
        sa.Column("required_documents", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("application_process", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("official_url", sa.String(500), nullable=False),
        sa.Column("helpline", sa.String(120), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "specialties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=True, unique=True),
        sa.Column("name", sa.String(180), nullable=False, unique=True),
        sa.Column("normalized_name", sa.String(180), nullable=False, unique=True),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
    )

    op.create_table(
        "treatments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("specialty_id", sa.Integer(), sa.ForeignKey("specialties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("code", sa.String(60), nullable=True, unique=True),
        sa.Column("name", sa.String(250), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
    )

    op.create_table(
        "treatment_packages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("specialty_id", sa.Integer(), sa.ForeignKey("specialties.id", ondelete="SET NULL"), nullable=True),
        sa.Column("treatment_id", sa.Integer(), sa.ForeignKey("treatments.id", ondelete="SET NULL"), nullable=True),
        sa.Column("package_code", sa.String(80), nullable=False),
        sa.Column("package_name", sa.String(300), nullable=False),
        sa.Column("procedure_details", sa.Text(), nullable=True),
        sa.Column("max_coverage_inr", sa.Integer(), nullable=True),
        sa.Column("official_source_url", sa.String(500), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("scheme_id", "package_code", name="uq_scheme_package_code"),
    )

    op.create_table(
        "data_sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(220), nullable=False, unique=True),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("source_type", sa.String(40), nullable=False),
        sa.Column("source_url", sa.String(600), nullable=False),
        sa.Column("access_status", sa.String(50), nullable=False, server_default="accessible"),
        sa.Column("robots_policy", sa.String(120), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "hospitals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("canonical_name", sa.String(300), nullable=False),
        sa.Column("normalized_name", sa.String(300), nullable=False),
        sa.Column(
            "hospital_type",
            sa.Enum("government", "private", "trust", "diagnostic", name="hospital_type_enum"),
            nullable=False,
        ),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("normalized_address", sa.Text(), nullable=False),
        sa.Column("city", sa.String(120), nullable=True),
        sa.Column("mandal", sa.String(120), nullable=True),
        sa.Column("pincode", sa.String(15), nullable=True),
        sa.Column("district_id", sa.Integer(), sa.ForeignKey("districts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("phone", sa.String(180), nullable=True),
        sa.Column("email", sa.String(180), nullable=True),
        sa.Column("website", sa.String(350), nullable=True),
        sa.Column("aarogya_mithra_contact", sa.String(250), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("location", Geography(geometry_type="POINT", srid=4326), nullable=True),
        sa.Column("nabh_accredited", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("primary_source_url", sa.String(600), nullable=True),
        sa.Column("embedding", Vector(384), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_hospitals_district_type", "hospitals", ["district_id", "hospital_type"])
    op.create_index("ix_hospitals_norm_name_district", "hospitals", ["normalized_name", "district_id"])

    op.create_table(
        "hospital_schemes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("hospital_id", sa.Integer(), sa.ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("empanelment_code", sa.String(120), nullable=True),
        sa.Column("official_source_url", sa.String(600), nullable=False),
        sa.Column("source_document_ref", sa.String(400), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "verification_status",
            sa.Enum(
                "officially_verified",
                "verification_pending",
                "outdated",
                "conflicting_information",
                "information_unavailable",
                name="verification_status_enum",
            ),
            nullable=False,
        ),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("is_delisted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("hospital_id", "scheme_id", name="uq_hospital_scheme"),
    )

    op.create_table(
        "hospital_specialties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("hospital_id", sa.Integer(), sa.ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False),
        sa.Column("specialty_id", sa.Integer(), sa.ForeignKey("specialties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True),
        sa.Column(
            "verification_status",
            sa.Enum(
                "officially_verified",
                "verification_pending",
                "outdated",
                "conflicting_information",
                "information_unavailable",
                name="specialty_verification_status_enum",
            ),
            nullable=False,
        ),
        sa.Column("source_url", sa.String(600), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("hospital_id", "specialty_id", name="uq_hospital_specialty"),
    )

    op.create_table(
        "verification_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("hospital_id", sa.Integer(), sa.ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("hospital_scheme_id", sa.Integer(), sa.ForeignKey("hospital_schemes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("previous_status", sa.String(50), nullable=True),
        sa.Column("new_status", sa.String(50), nullable=False),
        sa.Column("change_reason", sa.Text(), nullable=False),
        sa.Column("source_url", sa.String(600), nullable=True),
        sa.Column("source_document_ref", sa.String(400), nullable=True),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("changed_by", sa.String(180), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "admin_users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(200), nullable=False, unique=True),
        sa.Column("full_name", sa.String(180), nullable=False),
        sa.Column("hashed_password", sa.String(300), nullable=False),
        sa.Column("role", sa.Enum("super_admin", "verifier", "data_engineer", name="admin_role_enum"), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "user_feedback",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("hospital_id", sa.Integer(), sa.ForeignKey("hospitals.id", ondelete="SET NULL"), nullable=True),
        sa.Column("scheme_id", sa.Integer(), sa.ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("feedback_type", sa.String(50), nullable=False),
        sa.Column("reporter_name", sa.String(150), nullable=False),
        sa.Column("reporter_email", sa.String(200), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("suggested_correction", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("status", sa.String(40), nullable=False, server_default="pending"),
        sa.Column("admin_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "ingestion_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("data_source_id", sa.Integer(), sa.ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False),
        sa.Column("job_type", sa.String(80), nullable=False),
        sa.Column("status", sa.String(40), nullable=False),
        sa.Column("records_fetched", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("records_inserted", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("records_updated", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("duplicates_merged", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("outdated_flagged", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("snapshot_hash", sa.String(128), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )

    # Grant read-only privileges to swasthya_reader if the role exists
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'swasthya_reader') THEN
                GRANT SELECT ON ALL TABLES IN SCHEMA public TO swasthya_reader;
            END IF;
        END
        $$;
        """
    )


def downgrade() -> None:
    for tbl in [
        "ingestion_logs",
        "user_feedback",
        "admin_users",
        "verification_history",
        "hospital_specialties",
        "hospital_schemes",
        "hospitals",
        "data_sources",
        "treatment_packages",
        "treatments",
        "specialties",
        "schemes",
        "districts",
    ]:
        op.drop_table(tbl)
