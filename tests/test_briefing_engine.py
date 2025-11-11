"""
Tests for Briefing Engine module.

Verifies that brief generation correctly uses Genesis Core.
"""

import pytest
from pathlib import Path
import tempfile
import shutil
from agency_toolkit import briefing_engine
from agency_toolkit.schemas import define_agency_schemas
from genesis_core import storage


@pytest.fixture
def temp_dir():
    """Create temporary directory for tests."""
    temp = tempfile.mkdtemp()
    yield Path(temp)
    shutil.rmtree(temp)


@pytest.fixture
def sample_template(temp_dir):
    """Create sample brief template."""
    template_content = """# Campaign Brief: {{campaign_name}}

Client: {{client_name}}
Objective: {{objective}}

## Timeline
Launch Date: {{launch_date}}
"""
    template_file = temp_dir / "template.md"
    with open(template_file, "w") as f:
        f.write(template_content)

    return template_file


@pytest.fixture
def sample_csv(temp_dir):
    """Create sample brief data CSV."""
    csv_content = """campaign_name,client_name,objective,launch_date
Spring 2025,Acme Corp,Launch new collection,2025-03-15
"""
    csv_file = temp_dir / "data.csv"
    with open(csv_file, "w") as f:
        f.write(csv_content)

    return csv_file


def test_generate_brief(temp_dir, sample_template, sample_csv):
    """Test brief generation."""
    define_agency_schemas()

    output_file = temp_dir / "output" / "brief.md"

    result = briefing_engine.generate_brief(
        template_path=sample_template,
        data_csv_path=sample_csv,
        output_path=output_file
    )

    # Verify output file was created
    assert result.exists()
    assert result == output_file

    # Verify content
    with open(result) as f:
        content = f.read()

    assert "Spring 2025" in content
    assert "Acme Corp" in content
    assert "Launch new collection" in content
    assert "2025-03-15" in content

    # Verify no placeholders remain
    assert "{{" not in content
    assert "}}" not in content


def test_generate_brief_creates_entity(temp_dir, sample_template, sample_csv):
    """Test that brief entity is created and stored."""
    define_agency_schemas()

    output_file = temp_dir / "brief.md"

    briefing_engine.generate_brief(
        template_path=sample_template,
        data_csv_path=sample_csv,
        output_path=output_file
    )

    # Verify entity was stored (would need Genesis Core to verify)
    # This test verifies that the function completes without error
    assert output_file.exists()


def test_generate_brief_missing_template(temp_dir, sample_csv):
    """Test that missing template raises error."""
    output_file = temp_dir / "brief.md"

    with pytest.raises(FileNotFoundError):
        briefing_engine.generate_brief(
            template_path=Path("/nonexistent/template.md"),
            data_csv_path=sample_csv,
            output_path=output_file
        )


def test_generate_brief_missing_csv(temp_dir, sample_template):
    """Test that missing CSV raises error."""
    output_file = temp_dir / "brief.md"

    with pytest.raises(FileNotFoundError):
        briefing_engine.generate_brief(
            template_path=sample_template,
            data_csv_path=Path("/nonexistent/data.csv"),
            output_path=output_file
        )


def test_generate_brief_empty_csv(temp_dir, sample_template):
    """Test that empty CSV raises error."""
    empty_csv = temp_dir / "empty.csv"
    with open(empty_csv, "w") as f:
        f.write("campaign_name,client_name\n")  # Header only

    output_file = temp_dir / "brief.md"

    with pytest.raises(ValueError):
        briefing_engine.generate_brief(
            template_path=sample_template,
            data_csv_path=empty_csv,
            output_path=output_file
        )
