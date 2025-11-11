"""
Tests for Project Manager module.

Verifies that project management correctly uses Genesis Core.
"""

import pytest
from pathlib import Path
import json
import tempfile
import shutil
from agency_toolkit import project_manager
from agency_toolkit.schemas import define_agency_schemas
from genesis_core import storage


@pytest.fixture
def temp_dir():
    """Create temporary directory for tests."""
    temp = tempfile.mkdtemp()
    yield Path(temp)
    shutil.rmtree(temp)


@pytest.fixture
def sample_project_json(temp_dir):
    """Create sample project.json file."""
    project_data = {
        "project_id": "test_project_001",
        "client_name": "Test Client",
        "campaign_name": "Test Campaign",
        "brief": "This is a test brief",
        "status": "active",
        "created_at": "2025-01-01T00:00:00"
    }

    project_file = temp_dir / "project.json"
    with open(project_file, "w") as f:
        json.dump(project_data, f)

    return project_file


def test_create_project(sample_project_json):
    """Test project creation using Genesis Core."""
    define_agency_schemas()

    project = project_manager.create_project(sample_project_json)

    # Verify project structure
    assert project is not None
    assert "id" in project
    assert "type" in project
    assert "data" in project
    assert project["type"] == "AgencyProject"

    # Verify data
    assert project["data"]["project_id"] == "test_project_001"
    assert project["data"]["client_name"] == "Test Client"


def test_create_project_adds_timestamp(temp_dir):
    """Test that timestamp is added if not present."""
    define_agency_schemas()

    project_data = {
        "project_id": "test_project_002",
        "client_name": "Test Client",
        "campaign_name": "Test Campaign",
        "brief": "Test brief",
        "status": "active"
        # No created_at
    }

    project_file = temp_dir / "project.json"
    with open(project_file, "w") as f:
        json.dump(project_data, f)

    project = project_manager.create_project(project_file)

    # Should have added created_at
    assert "created_at" in project["data"]
    assert project["data"]["created_at"] is not None


def test_setup_folder_structure(temp_dir):
    """Test folder structure creation."""
    folders = ["01_Brief", "02_Assets/Images", "03_Output"]

    folder_map = project_manager.setup_folder_structure(
        project_id="test_project",
        folders=folders,
        base_path=temp_dir
    )

    # Verify folders were created
    for folder in folders:
        expected_path = temp_dir / "test_project" / folder
        assert expected_path.exists()
        assert expected_path.is_dir()

    # Verify folder map
    assert len(folder_map) == len(folders)
    for folder in folders:
        assert folder in folder_map

    # Verify log file
    log_file = temp_dir / "test_project" / "folder_structure.txt"
    assert log_file.exists()


def test_create_project_invalid_data(temp_dir):
    """Test that invalid project data raises error."""
    define_agency_schemas()

    # Missing required field
    invalid_data = {
        "project_id": "test_003",
        # Missing other required fields
    }

    project_file = temp_dir / "invalid.json"
    with open(project_file, "w") as f:
        json.dump(invalid_data, f)

    with pytest.raises(ValueError):
        project_manager.create_project(project_file)


def test_create_project_missing_file():
    """Test that missing file raises error."""
    with pytest.raises(FileNotFoundError):
        project_manager.create_project(Path("/nonexistent/project.json"))
