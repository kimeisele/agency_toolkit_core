# 🎯 Agency Toolkit

**Production-ready agency workflow automation built on Genesis Core**

Agency Toolkit is a comprehensive extension that provides specialized modules for agency workflows: project management, brief generation, AI-powered image creation, and social media content production.

## 🌟 Features

- **Project Manager** - Project setup and folder structure automation
- **Briefing Engine** - Generate campaign briefs from templates + CSV data
- **Image Engine** - AI image generation with Pollinations.ai API
- **Social Factory** - Compose social media posts with images + text overlays
- **Built on Genesis Core** - Robust entity management, schema validation, and data persistence

## 🏗️ Architecture

Agency Toolkit is an **extension** built on top of [Genesis Core](https://github.com/kimeisele/genesis_core):

```
┌─────────────────────────────────────┐
│      Agency Toolkit (Extension)     │
│  ┌────────────┐  ┌────────────────┐ │
│  │  Project   │  │   Briefing     │ │
│  │  Manager   │  │   Engine       │ │
│  └────────────┘  └────────────────┘ │
│  ┌────────────┐  ┌────────────────┐ │
│  │   Image    │  │    Social      │ │
│  │   Engine   │  │   Factory      │ │
│  └────────────┘  └────────────────┘ │
└─────────────────────────────────────┘
              ↓ imports from
┌─────────────────────────────────────┐
│         Genesis Core (Base)          │
│  • Schema Management                 │
│  • Entity System                     │
│  • Storage & Persistence             │
│  • Validation                        │
└─────────────────────────────────────┘
```

**Key Principle:** Agency Toolkit **NEVER** reimplements Genesis Core functionality. All entity management, schema validation, and storage operations are delegated to Genesis Core.

## 📦 Installation

### Prerequisites

- Python 3.10+
- Git

### Install

```bash
# Clone repository
git clone https://github.com/kimeisele/agency_toolkit_core.git
cd agency_toolkit_core

# Install in development mode (automatically installs Genesis Core)
pip install -e .

# Or install from GitHub directly
pip install git+https://github.com/kimeisele/agency_toolkit_core.git
```

Genesis Core will be automatically installed as a dependency.

### Verify Installation

```bash
agency --help
agency version
```

## 🚀 Quick Start

### Run Example Project

Agency Toolkit includes a complete example project (ACME Spring 2025 campaign):

```bash
# Run full pipeline
agency run-full-pipeline examples/acme_spring_2025/

# This will:
# 1. Initialize project structure
# 2. Generate campaign brief
# 3. Generate AI images
# 4. Compose social media posts
```

### Individual Commands

```bash
# Initialize project
agency init-project examples/acme_spring_2025/project.json \
                    examples/acme_spring_2025/config.json

# Generate brief
agency generate-brief examples/acme_spring_2025/briefing_template.md \
                      examples/acme_spring_2025/briefing_data.csv \
                      output/brief.md

# Generate images
agency generate-images examples/acme_spring_2025/image_batch.csv \
                       examples/acme_spring_2025/style_templates.json \
                       output/images/

# Generate social posts
agency generate-social examples/acme_spring_2025/social_campaign.csv \
                       examples/acme_spring_2025/layout_templates.json \
                       output/image_output_log.csv \
                       output/social/
```

## 📚 Modules

### 1. Project Manager

Handles project creation and folder structure setup.

```python
from agency_toolkit import project_manager

# Create project (uses Genesis Core entity system)
project = project_manager.create_project("project.json")

# Setup folders
folders = project_manager.setup_folder_structure(
    project_id="my_project",
    folders=["01_Brief", "02_Assets", "03_Output"],
    base_path=Path("./projects")
)
```

### 2. Briefing Engine

Generates campaign briefs from templates + CSV data.

```python
from agency_toolkit import briefing_engine

# Generate brief (creates Brief entity via Genesis Core)
brief_path = briefing_engine.generate_brief(
    template_path=Path("template.md"),
    data_csv_path=Path("data.csv"),
    output_path=Path("output/brief.md")
)
```

**Template Format** (Markdown with `{{variables}}`):
```markdown
# Campaign: {{campaign_name}}
Client: {{client_name}}
Launch: {{launch_date}}
```

**CSV Format**:
```csv
campaign_name,client_name,launch_date
Spring 2025,Acme Corp,2025-03-15
```

### 3. Image Engine

Generates images using Pollinations.ai API.

```python
from agency_toolkit import image_engine

# Generate batch (creates ImageBatch entities via Genesis Core)
results = image_engine.generate_image_batch(
    batch_csv_path=Path("batch.csv"),
    style_templates_path=Path("styles.json"),
    output_dir=Path("output/images/")
)
```

**Batch CSV Format**:
```csv
image_id,output_name,base_prompt,style_key,quantity,notes
IMG001,hero_image,sunset beach scene,photorealistic,3,Main hero
```

**Style Templates JSON**:
```json
{
  "photorealistic": {
    "prompt_additions": "photorealistic, 8k, detailed",
    "aspect_ratio": "16:9",
    "provider": "pollinations"
  }
}
```

### 4. Social Factory

Composes social media posts (images + text overlays).

```python
from agency_toolkit import social_factory

# Generate posts (creates SocialPost entities via Genesis Core)
results = social_factory.generate_social_posts(
    campaign_csv_path=Path("campaign.csv"),
    layout_templates_path=Path("layouts.json"),
    image_log_path=Path("image_output_log.csv"),
    output_dir=Path("output/social/")
)
```

## 🧪 Testing

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=agency_toolkit --cov-report=term-missing

# Run specific test
pytest tests/test_project_manager.py -v
```

## 📋 Example Project Structure

The included ACME Spring 2025 example demonstrates a complete campaign:

```
examples/acme_spring_2025/
├── project.json              # Project metadata
├── config.json               # Folder configuration
├── briefing_template.md      # Brief template
├── briefing_data.csv         # Brief data
├── image_batch.csv           # Image generation specs
├── style_templates.json      # Image style definitions
├── social_campaign.csv       # Social post specs
└── layout_templates.json     # Social layout definitions

Generated outputs:
├── 01_Brief/
│   └── brief.md              # Generated brief
├── 02_Assets/
│   └── Images/               # Generated images
├── 03_Output/
│   └── Social_Posts/         # Composed social posts
├── image_output_log.csv      # Image generation log
└── social_output_log.csv     # Social post log
```

## 🔧 Development

### Project Structure

```
agency_toolkit_core/
├── agency_toolkit/           # Main package
│   ├── __init__.py
│   ├── schemas.py            # Schema definitions (uses Genesis Core)
│   ├── project_manager.py    # Project management module
│   ├── briefing_engine.py    # Brief generation module
│   ├── image_engine.py       # Image generation module
│   ├── social_factory.py     # Social media module
│   └── cli.py                # CLI interface
├── examples/                 # Example projects
├── tests/                    # Test suite
├── setup.py                  # Package setup
├── pyproject.toml            # Modern Python config
└── requirements.txt          # Dependencies
```

### Key Principles

1. **Never reimplement Genesis Core** - Always import and use Genesis Core functions
2. **Use Genesis Core for all data operations** - entity creation, storage, validation
3. **Agency Toolkit is an extension** - Adds specialized workflows on top of Genesis Core
4. **Keep it modular** - Each module has a single responsibility

### Adding New Modules

To add a new module to Agency Toolkit:

1. **Define schemas** in `schemas.py` using Genesis Core:
   ```python
   schema.define_schema("MyEntity", {...})
   ```

2. **Create module file** that imports Genesis Core:
   ```python
   from genesis_core import entity, storage, schema
   ```

3. **Use Genesis Core functions**:
   ```python
   my_entity = entity.create_entity("MyEntity", data)
   storage.store(my_entity["id"], my_entity)
   ```

4. **Add CLI command** in `cli.py`
5. **Write tests** that verify Genesis Core integration

## 🤝 Contributing

Contributions welcome! Please ensure:

- All new features use Genesis Core (no reimplementation)
- Tests pass: `pytest`
- Code follows style guide: `black .` and `ruff .`
- Documentation is updated

## 📝 License

MIT License - see LICENSE file

## 🔗 Links

- **Genesis Core**: https://github.com/kimeisele/genesis_core
- **Agency Toolkit**: https://github.com/kimeisele/agency_toolkit_core
- **Issues**: https://github.com/kimeisele/agency_toolkit_core/issues

## ⚡ Quick Reference

### CLI Commands

| Command | Description |
|---------|-------------|
| `agency init-project` | Initialize new project |
| `agency generate-brief` | Generate campaign brief |
| `agency generate-images` | Generate AI images |
| `agency generate-social` | Generate social posts |
| `agency run-full-pipeline` | Run complete workflow |
| `agency version` | Show version |
| `agency info` | Show toolkit info |

### Python API

```python
from agency_toolkit import (
    project_manager,
    briefing_engine,
    image_engine,
    social_factory
)

# All modules use Genesis Core internally
# No need to import genesis_core directly
```

---

**Built with ❤️ on Genesis Core**
