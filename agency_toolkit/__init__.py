"""
Agency Toolkit - Production-ready extension built on Genesis Core

A comprehensive toolkit for agency workflows including:
- Project management and folder structure setup
- Brief generation from templates
- Image generation and batch processing
- Social media content factory

Built on Genesis Core for robust schema management, entity handling,
and workflow orchestration.
"""

__version__ = "0.1.0"

# Import main modules for easy access
from . import schemas
from . import project_manager
from . import briefing_engine
from . import image_engine
from . import social_factory

__all__ = [
    "schemas",
    "project_manager",
    "briefing_engine",
    "image_engine",
    "social_factory",
]
