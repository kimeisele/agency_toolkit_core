"""
Agency Toolkit Schema Definitions

Uses genesis_core.schema to define all agency data structures.

IMPORTANT: This module imports and uses Genesis Core - it does NOT reimplement
any schema functionality. All schema management is delegated to Genesis Core.

Updated for Genesis Core 1.0.0 API:
- define_schema(name: str, fields: dict[str, type])
- Fields are defined as Python types (str, int, dict, list, etc.)
"""

from genesis_core import schema
from typing import Any


def define_agency_schemas():
    """
    Define all agency toolkit schemas using Genesis Core.

    This function registers all agency-specific schemas with the Genesis Core
    schema system. Schemas are used for validation and entity creation.

    Updated for Genesis Core 1.0.0:
    - Uses new API: schema.define_schema(name, fields)
    - Fields use Python types instead of type strings
    """

    # Project Schema
    schema.define_schema("AgencyProject", {
        "project_id": str,
        "client_name": str,
        "campaign_name": str,
        "brief": str,
        "status": str,  # active, completed, archived
        "created_at": str,
    })

    # Image Batch Schema
    schema.define_schema("ImageBatch", {
        "image_id": str,
        "output_name": str,
        "base_prompt": str,
        "style_key": str,
        "quantity": int,
        "status": str,  # pending, generated, approved
        "notes": str,
    })

    # Style Template Schema
    schema.define_schema("StyleTemplate", {
        "style_key": str,
        "prompt_additions": str,
        "color_grading": str,
        "provider": str,
        "aspect_ratio": str,
        "quality_check": str,
    })

    # Social Post Schema
    schema.define_schema("SocialPost", {
        "post_id": str,
        "platform": str,
        "post_type": str,
        "text_headline": str,
        "text_body": str,
        "style_layout_key": str,
        "image_asset_name": str,
        "call_to_action": str,
        "posting_date": str,
        "status": str,  # draft, approved, scheduled
    })

    # Layout Template Schema
    schema.define_schema("LayoutTemplate", {
        "layout_key": str,
        "platform": str,
        "format": str,
        "text_overlay": dict,
        "brand_logo": dict,
        "color_palette": list,
    })

    # Brief Entity Schema (for briefing engine)
    schema.define_schema("Brief", {
        "id": str,
        "content": str,
        "data": dict,
    })


# Initialize schemas on module import
# This ensures schemas are available when any module imports from agency_toolkit
define_agency_schemas()
