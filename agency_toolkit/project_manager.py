"""
Project Manager Module

Handles project creation and folder structure setup.
Uses ONLY Genesis Core functions - no reimplementation.

Key Genesis Core imports:
- entity: For creating and managing project entities
- storage: For persisting project data
- schema: For validating project data

Updated for Genesis Core 1.0.0:
- Entities are now Entity objects with .id, .schema_name, .data attributes
- Validation returns ValidationResult with .is_valid and .errors
"""

from pathlib import Path
from genesis_core import entity, storage, schema
import json
from datetime import datetime
from typing import Dict, List


def create_project(project_json_path: Path):
    """
    Create a new agency project.

    Uses Genesis Core:
    - schema.validate_data() to validate project data
    - entity.create_entity() to create project entity
    - storage.store() to persist project

    Args:
        project_json_path: Path to project.json file

    Returns:
        Entity object created by Genesis Core

    Raises:
        ValueError: If project data is invalid
        FileNotFoundError: If project.json doesn't exist
    """
    # Read project data
    if not project_json_path.exists():
        raise FileNotFoundError(f"Project file not found: {project_json_path}")

    with open(project_json_path) as f:
        project_data = json.load(f)

    # Add timestamp if not present
    if "created_at" not in project_data:
        project_data["created_at"] = datetime.now().isoformat()

    # Validate against schema using Genesis Core
    validation_result = schema.validate_data("AgencyProject", project_data)
    if not validation_result.is_valid:
        raise ValueError(f"Invalid project data: {', '.join(validation_result.errors)}")

    # Create entity using Genesis Core (returns Entity object)
    project = entity.create_entity("AgencyProject", project_data)

    # Store using Genesis Core
    storage.store(project.id, project)

    return project


def setup_folder_structure(
    project_id: str,
    folders: List[str],
    base_path: Path
) -> Dict[str, str]:
    """
    Create project folder structure.

    This function creates the physical folder structure and stores
    the mapping using Genesis Core storage.

    Args:
        project_id: Project identifier
        folders: List of folder paths to create (e.g., ["01_Brief", "02_Assets"])
        base_path: Base directory for project

    Returns:
        Dictionary mapping folder names to absolute paths

    Example:
        >>> setup_folder_structure(
        ...     "acme_spring_2025",
        ...     ["01_Brief", "02_Assets/Images", "03_Output"],
        ...     Path("./examples")
        ... )
        {
            "01_Brief": "/path/to/examples/acme_spring_2025/01_Brief",
            "02_Assets/Images": "/path/to/examples/acme_spring_2025/02_Assets/Images",
            ...
        }
    """
    project_path = base_path / project_id
    project_path.mkdir(parents=True, exist_ok=True)

    folder_map = {}
    for folder in folders:
        folder_path = project_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)
        folder_map[folder] = str(folder_path.absolute())

    # Store folder structure using Genesis Core
    storage.store(f"{project_id}_folders", folder_map)

    # Write log file for human reference
    log_path = project_path / "folder_structure.txt"
    with open(log_path, "w") as f:
        f.write(f"Project Folder Structure: {project_id}\n")
        f.write(f"Created: {datetime.now().isoformat()}\n\n")
        for folder, path in folder_map.items():
            f.write(f"{folder}: {path}\n")

    return folder_map


def get_project(project_id: str):
    """
    Retrieve project by ID using Genesis Core storage.

    Args:
        project_id: Project identifier (UUID)

    Returns:
        Entity object from Genesis Core

    Raises:
        KeyError: If project doesn't exist
    """
    return storage.retrieve(project_id)


def get_project_folders(project_id: str) -> Dict[str, str]:
    """
    Retrieve project folder structure using Genesis Core storage.

    Args:
        project_id: Project identifier

    Returns:
        Dictionary mapping folder names to paths

    Raises:
        KeyError: If folder structure doesn't exist
    """
    return storage.retrieve(f"{project_id}_folders")
