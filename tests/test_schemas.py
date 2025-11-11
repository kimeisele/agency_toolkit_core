"""
Tests for Agency Toolkit schemas.

Verifies that schemas are correctly defined using Genesis Core.
"""

import pytest
from genesis_core import schema
from agency_toolkit.schemas import define_agency_schemas


def test_schema_initialization():
    """Test that all agency schemas are defined."""
    define_agency_schemas()

    # Verify all expected schemas are registered
    expected_schemas = [
        "AgencyProject",
        "ImageBatch",
        "StyleTemplate",
        "SocialPost",
        "LayoutTemplate",
        "Brief"
    ]

    for schema_name in expected_schemas:
        # Should not raise exception
        retrieved_schema = schema.get_schema(schema_name)
        assert retrieved_schema is not None
        assert retrieved_schema["name"] == schema_name


def test_agency_project_schema():
    """Test AgencyProject schema structure."""
    project_schema = schema.get_schema("AgencyProject")

    required_fields = ["project_id", "client_name", "campaign_name", "brief", "status", "created_at"]

    for field in required_fields:
        assert field in project_schema["fields"]
        assert project_schema["fields"][field]["required"] is True


def test_image_batch_schema():
    """Test ImageBatch schema structure."""
    image_schema = schema.get_schema("ImageBatch")

    required_fields = ["image_id", "output_name", "base_prompt", "style_key", "quantity", "status"]

    for field in required_fields:
        assert field in image_schema["fields"]
        assert image_schema["fields"][field]["required"] is True

    # Notes should be optional
    assert image_schema["fields"]["notes"]["required"] is False


def test_social_post_schema():
    """Test SocialPost schema structure."""
    social_schema = schema.get_schema("SocialPost")

    required_fields = ["post_id", "platform", "post_type", "text_headline", "style_layout_key", "image_asset_name", "status"]

    for field in required_fields:
        assert field in social_schema["fields"]
        assert social_schema["fields"][field]["required"] is True

    # Some fields should be optional
    optional_fields = ["text_body", "call_to_action", "posting_date"]
    for field in optional_fields:
        assert social_schema["fields"][field]["required"] is False


def test_schema_validation():
    """Test that schema validation works correctly."""
    # Valid project data
    valid_project = {
        "project_id": "test_001",
        "client_name": "Test Client",
        "campaign_name": "Test Campaign",
        "brief": "Test brief content",
        "status": "active",
        "created_at": "2025-01-01T00:00:00"
    }

    assert schema.validate_data("AgencyProject", valid_project) is True

    # Invalid project data (missing required field)
    invalid_project = {
        "project_id": "test_001",
        "client_name": "Test Client",
        # Missing campaign_name
        "brief": "Test brief",
        "status": "active",
        "created_at": "2025-01-01T00:00:00"
    }

    assert schema.validate_data("AgencyProject", invalid_project) is False
