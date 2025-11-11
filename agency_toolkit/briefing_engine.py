"""
Briefing Engine Module

Generates campaign briefs from templates and CSV data.
Uses Genesis Core for data handling and entity management.

Key Genesis Core imports:
- entity: For creating brief entities
- storage: For persisting briefs
"""

from pathlib import Path
from genesis_core import entity, storage
import csv
from typing import Dict


def generate_brief(
    template_path: Path,
    data_csv_path: Path,
    output_path: Path
) -> Path:
    """
    Generate campaign brief from template + CSV data.

    This function:
    1. Reads a markdown template with {{variable}} placeholders
    2. Reads CSV data (uses first row)
    3. Replaces all {{variable}} with values from CSV
    4. Creates a Brief entity using Genesis Core
    5. Stores the brief using Genesis Core storage
    6. Writes the final brief to output file

    Uses Genesis Core:
    - entity.create_entity() to create brief entity
    - storage.store() to persist brief data

    Args:
        template_path: Path to markdown template with {{placeholders}}
        data_csv_path: Path to CSV file with data (first row used)
        output_path: Path where final brief should be written

    Returns:
        Path to generated brief file

    Raises:
        FileNotFoundError: If template or CSV doesn't exist
        ValueError: If CSV is empty

    Example:
        Template: "Campaign for {{client_name}} - {{campaign_name}}"
        CSV: client_name,campaign_name
             Acme Corp,Spring 2025
        Result: "Campaign for Acme Corp - Spring 2025"
    """
    # Validate inputs
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")
    if not data_csv_path.exists():
        raise FileNotFoundError(f"Data CSV not found: {data_csv_path}")

    # Read template
    with open(template_path) as f:
        template = f.read()

    # Read CSV data (first row)
    with open(data_csv_path) as f:
        reader = csv.DictReader(f)
        try:
            brief_data = next(reader)
        except StopIteration:
            raise ValueError(f"CSV file is empty: {data_csv_path}")

    # Replace template variables
    brief_content = template
    for key, value in brief_data.items():
        placeholder = f"{{{{{key}}}}}"
        brief_content = brief_content.replace(placeholder, value)

    # Create brief entity using Genesis Core
    brief_entity = entity.create_entity("Brief", {
        "id": f"brief_{brief_data.get('campaign_name', 'unknown').replace(' ', '_')}",
        "content": brief_content,
        "data": brief_data,
    })

    # Store using Genesis Core (entity.id is auto-generated UUID)
    storage.store(brief_entity.id, brief_entity)

    # Write output file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(brief_content)

    return output_path


def get_brief(brief_id: str):
    """
    Retrieve brief by ID using Genesis Core storage.

    Args:
        brief_id: Brief identifier (UUID)

    Returns:
        Brief Entity object from Genesis Core

    Raises:
        KeyError: If brief doesn't exist
    """
    return storage.retrieve(brief_id)


def generate_multi_brief(
    template_path: Path,
    data_csv_path: Path,
    output_dir: Path
) -> list[Path]:
    """
    Generate multiple briefs from CSV (one per row).

    Similar to generate_brief() but processes all rows in CSV,
    creating one brief file per row.

    Args:
        template_path: Path to markdown template
        data_csv_path: Path to CSV with multiple rows
        output_dir: Directory where briefs should be written

    Returns:
        List of paths to generated brief files
    """
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")
    if not data_csv_path.exists():
        raise FileNotFoundError(f"Data CSV not found: {data_csv_path}")

    # Read template
    with open(template_path) as f:
        template = f.read()

    # Read all CSV rows
    with open(data_csv_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError(f"CSV file is empty: {data_csv_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    generated_files = []

    for i, brief_data in enumerate(rows):
        # Replace template variables
        brief_content = template
        for key, value in brief_data.items():
            placeholder = f"{{{{{key}}}}}"
            brief_content = brief_content.replace(placeholder, value)

        # Create brief entity
        brief_entity = entity.create_entity("Brief", {
            "id": f"brief_{brief_data.get('campaign_name', f'row_{i}').replace(' ', '_')}",
            "content": brief_content,
            "data": brief_data,
        })

        # Store (entity.id is auto-generated UUID)
        storage.store(brief_entity.id, brief_entity)

        # Write output
        output_file = output_dir / f"brief_{i+1:03d}.md"
        with open(output_file, "w") as f:
            f.write(brief_content)

        generated_files.append(output_file)

    return generated_files
