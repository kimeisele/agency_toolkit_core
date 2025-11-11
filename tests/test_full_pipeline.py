"""
Full pipeline integration test.

Tests the complete agency workflow using the example project.
This test verifies that all modules work together correctly.
"""

import pytest
from pathlib import Path
import shutil
from agency_toolkit import project_manager, briefing_engine
from agency_toolkit.schemas import define_agency_schemas


@pytest.fixture
def example_dir():
    """Return path to example project."""
    return Path("examples/acme_spring_2025")


def test_example_project_exists(example_dir):
    """Verify example project structure exists."""
    assert example_dir.exists(), "Example project directory should exist"

    required_files = [
        "project.json",
        "config.json",
        "briefing_template.md",
        "briefing_data.csv",
        "image_batch.csv",
        "style_templates.json",
        "social_campaign.csv",
        "layout_templates.json"
    ]

    for file in required_files:
        file_path = example_dir / file
        assert file_path.exists(), f"Required file missing: {file}"


def test_project_creation(example_dir):
    """Test project creation step."""
    define_agency_schemas()

    project = project_manager.create_project(example_dir / "project.json")

    assert project is not None
    assert project["data"]["project_id"] == "acme_spring_2025"
    assert project["data"]["client_name"] == "Acme Corporation"
    assert project["data"]["campaign_name"] == "Spring Collection 2025"


def test_brief_generation(example_dir):
    """Test brief generation step."""
    define_agency_schemas()

    output_file = example_dir / "01_Brief" / "test_brief.md"

    result = briefing_engine.generate_brief(
        template=example_dir / "briefing_template.md",
        data_csv=example_dir / "briefing_data.csv",
        output=output_file
    )

    assert result.exists()

    # Verify content
    with open(result) as f:
        content = f.read()

    assert "Acme Corporation" in content
    assert "Spring Collection 2025" in content
    assert "{{" not in content  # No unresolved placeholders

    # Cleanup
    if output_file.exists():
        output_file.unlink()


def test_schema_validation():
    """Test that all schemas are properly defined."""
    define_agency_schemas()

    from genesis_core import schema

    schemas = [
        "AgencyProject",
        "ImageBatch",
        "SocialPost",
        "Brief"
    ]

    for schema_name in schemas:
        s = schema.get_schema(schema_name)
        assert s is not None
        assert s["name"] == schema_name


def test_import_genesis_core():
    """Verify that Genesis Core is correctly imported."""
    from genesis_core import entity, storage, schema

    # These should be available
    assert entity is not None
    assert storage is not None
    assert schema is not None

    # Verify functions exist
    assert hasattr(entity, 'create_entity')
    assert hasattr(storage, 'store')
    assert hasattr(schema, 'define_schema')


def test_no_genesis_core_reimplementation():
    """
    Verify that agency_toolkit does not reimplement Genesis Core.

    This test checks that the agency_toolkit modules import from
    genesis_core rather than reimplementing functionality.
    """
    import agency_toolkit.project_manager as pm
    import agency_toolkit.briefing_engine as be
    import agency_toolkit.schemas as schemas

    # Check imports - these modules should import from genesis_core
    import inspect

    # Check project_manager imports
    pm_source = inspect.getsource(pm)
    assert "from genesis_core import" in pm_source
    assert "import genesis_core" in pm_source or "from genesis_core" in pm_source

    # Check briefing_engine imports
    be_source = inspect.getsource(be)
    assert "from genesis_core import" in be_source

    # Check schemas imports
    schemas_source = inspect.getsource(schemas)
    assert "from genesis_core import" in schemas_source


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
