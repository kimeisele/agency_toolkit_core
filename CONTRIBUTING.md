# Contributing to Agency Toolkit

Thank you for your interest in contributing to Agency Toolkit! This document provides guidelines and instructions for contributing.

## Core Principles

Agency Toolkit is built as an **extension** on top of Genesis Core. When contributing, you must follow these principles:

### 1. NEVER Reimplement Genesis Core

❌ **DON'T:**
```python
# Bad - reimplementing entity creation
def create_entity(type_name, data):
    return {"type": type_name, "data": data, "id": generate_id()}
```

✅ **DO:**
```python
# Good - using Genesis Core
from genesis_core import entity

def create_my_entity(data):
    return entity.create_entity("MyEntityType", data)
```

### 2. Always Import from Genesis Core

All data management operations should use Genesis Core:

```python
from genesis_core import entity, storage, schema

# Schema definition
schema.define_schema("MyType", {...})

# Entity creation
my_entity = entity.create_entity("MyType", data)

# Storage
storage.store(my_entity["id"], my_entity)

# Retrieval
retrieved = storage.retrieve(entity_id)
```

### 3. Agency Toolkit = Extension Logic Only

Agency Toolkit should only contain:
- Business logic specific to agency workflows
- Integration with external APIs (e.g., Pollinations.ai)
- CLI commands and user interfaces
- Workflow orchestration

## Development Setup

### Prerequisites

- Python 3.10+
- Git
- Virtual environment tool (venv, conda, etc.)

### Setup

```bash
# Clone repository
git clone https://github.com/kimeisele/agency_toolkit_core.git
cd agency_toolkit_core

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Verify installation
agency --help
pytest
```

## Making Changes

### 1. Create a Branch

```bash
git checkout -b feature/my-new-feature
# or
git checkout -b fix/bug-description
```

### 2. Make Your Changes

Follow these guidelines:

#### Code Style

- Use Black for formatting: `black .`
- Use Ruff for linting: `ruff .`
- Follow PEP 8
- Use type hints where appropriate

#### Module Structure

When creating a new module:

```python
"""
Module Name

Brief description of what this module does.

Key Genesis Core imports:
- entity: For creating entities
- storage: For data persistence
- schema: For validation
"""

from genesis_core import entity, storage, schema
from pathlib import Path
from typing import List, Dict

# Your code here...
```

#### Documentation

- Add docstrings to all functions and classes
- Use Google-style docstrings
- Include examples where helpful

Example:
```python
def my_function(param1: str, param2: int) -> dict:
    """
    Brief description.

    Longer description if needed. Explain what Genesis Core
    functions are used and why.

    Uses Genesis Core:
    - entity.create_entity() to create entity
    - storage.store() to persist data

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When validation fails

    Example:
        >>> result = my_function("test", 42)
        >>> print(result)
        {...}
    """
    # Implementation
```

### 3. Write Tests

All new features must include tests.

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=agency_toolkit

# Run specific test file
pytest tests/test_my_module.py -v
```

Test structure:
```python
"""
Tests for My Module.

Verifies that the module correctly uses Genesis Core.
"""

import pytest
from agency_toolkit import my_module
from genesis_core import storage

def test_my_feature():
    """Test that my feature works correctly."""
    result = my_module.my_function("test", 42)
    assert result is not None
    # Add more assertions

def test_genesis_core_integration():
    """Test that Genesis Core is used correctly."""
    # Verify entity creation, storage, etc.
    pass
```

### 4. Update Documentation

- Update README.md if adding new features
- Add docstrings to new code
- Update CLI help text if adding commands

### 5. Commit Your Changes

Use clear, descriptive commit messages:

```bash
git add .
git commit -m "feat: Add new image filter module

- Implements image filtering using Genesis Core entities
- Adds CLI command for batch filtering
- Includes tests and documentation"
```

Commit message format:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Adding or updating tests
- `refactor:` - Code refactoring
- `style:` - Code style changes (formatting)
- `chore:` - Maintenance tasks

## Testing Guidelines

### Required Tests

1. **Unit tests** - Test individual functions
2. **Integration tests** - Test module interactions
3. **Genesis Core integration** - Verify correct usage of Genesis Core

### Test Categories

```python
# Test correct behavior
def test_function_returns_expected_result():
    result = my_function(valid_input)
    assert result == expected_output

# Test error handling
def test_function_raises_error_on_invalid_input():
    with pytest.raises(ValueError):
        my_function(invalid_input)

# Test Genesis Core usage
def test_function_uses_genesis_core():
    """Verify that function uses Genesis Core, not reimplementation."""
    result = my_function(data)
    # Verify entity was created via Genesis Core
    # Verify data was stored via Genesis Core
```

## Pull Request Process

### Before Submitting

1. **Run all tests**: `pytest`
2. **Check code style**: `black . && ruff .`
3. **Update documentation** if needed
4. **Verify no Genesis Core reimplementation**

### Submit PR

1. Push your branch to GitHub
2. Create Pull Request with description:
   - What changes were made
   - Why the changes are needed
   - How to test the changes
   - Screenshots (if UI changes)

### PR Review

- Maintainers will review your code
- Address any feedback
- Once approved, your PR will be merged

## Code Review Checklist

Reviewers will check:

- [ ] No reimplementation of Genesis Core
- [ ] All data operations use Genesis Core
- [ ] Tests pass
- [ ] Code follows style guide
- [ ] Documentation is complete
- [ ] No breaking changes (or properly documented)
- [ ] Commit messages are clear

## Adding New Modules

To add a new module to Agency Toolkit:

### 1. Define Schema

In `agency_toolkit/schemas.py`:

```python
def define_agency_schemas():
    # ... existing schemas ...

    # New schema
    schema.define_schema("MyNewEntity", {
        "name": "MyNewEntity",
        "fields": {
            "id": {"type": "string", "required": True},
            "name": {"type": "string", "required": True},
            # ... more fields
        }
    })
```

### 2. Create Module File

Create `agency_toolkit/my_module.py`:

```python
"""
My Module

Description of what this module does.

Key Genesis Core imports:
- entity: For creating MyNewEntity entities
- storage: For persisting data
"""

from genesis_core import entity, storage
from pathlib import Path

def my_main_function(input_path: Path) -> dict:
    """
    Main function description.

    Uses Genesis Core:
    - entity.create_entity() to create entities
    - storage.store() to persist data

    Args:
        input_path: Path to input file

    Returns:
        Created entity
    """
    # Read input
    data = load_input(input_path)

    # Create entity using Genesis Core
    my_entity = entity.create_entity("MyNewEntity", data)

    # Store using Genesis Core
    storage.store(my_entity["id"], my_entity)

    return my_entity
```

### 3. Add CLI Command

In `agency_toolkit/cli.py`:

```python
@app.command()
def my_command(
    input_file: Path = typer.Argument(..., help="Input file")
):
    """
    Description of CLI command.

    Example:
        agency my-command input.json
    """
    typer.echo("🚀 Running my command...")

    try:
        result = my_module.my_main_function(input_file)
        typer.echo(f"✅ Success: {result['id']}")
    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)
```

### 4. Write Tests

Create `tests/test_my_module.py`:

```python
"""
Tests for My Module.
"""

import pytest
from agency_toolkit import my_module

def test_my_function():
    """Test my function."""
    result = my_module.my_main_function(test_input)
    assert result is not None

def test_genesis_core_integration():
    """Verify Genesis Core usage."""
    # Test that entities are created correctly
    # Test that storage is used correctly
    pass
```

### 5. Update Documentation

Update README.md with:
- New module description
- CLI command documentation
- Python API examples

## Questions?

- Open an issue on GitHub
- Tag maintainers in your PR
- Check existing issues and PRs for examples

## Code of Conduct

- Be respectful and constructive
- Help others learn and grow
- Focus on the code, not the person
- Follow the project's technical guidelines

Thank you for contributing! 🎉
