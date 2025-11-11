"""
Agency Toolkit Schema Definitions

Uses genesis_core.schema to define all agency data structures.

IMPORTANT: This module imports and uses Genesis Core - it does NOT reimplement
any schema functionality. All schema management is delegated to Genesis Core.
"""

from genesis_core import schema


def define_agency_schemas():
    """
    Define all agency toolkit schemas using Genesis Core.

    This function registers all agency-specific schemas with the Genesis Core
    schema system. Schemas are used for validation and entity creation.
    """

    # Project Schema
    schema.define_schema("AgencyProject", {
        "name": "AgencyProject",
        "fields": {
            "project_id": {"type": "string", "required": True},
            "client_name": {"type": "string", "required": True},
            "campaign_name": {"type": "string", "required": True},
            "brief": {"type": "string", "required": True},
            "status": {"type": "string", "required": True},  # active, completed, archived
            "created_at": {"type": "string", "required": True},
        }
    })

    # Image Batch Schema
    schema.define_schema("ImageBatch", {
        "name": "ImageBatch",
        "fields": {
            "image_id": {"type": "string", "required": True},
            "output_name": {"type": "string", "required": True},
            "base_prompt": {"type": "string", "required": True},
            "style_key": {"type": "string", "required": True},
            "quantity": {"type": "integer", "required": True},
            "status": {"type": "string", "required": True},  # pending, generated, approved
            "notes": {"type": "string", "required": False},
        }
    })

    # Style Template Schema
    schema.define_schema("StyleTemplate", {
        "name": "StyleTemplate",
        "fields": {
            "style_key": {"type": "string", "required": True},
            "prompt_additions": {"type": "string", "required": True},
            "color_grading": {"type": "string", "required": False},
            "provider": {"type": "string", "required": True},
            "aspect_ratio": {"type": "string", "required": True},
            "quality_check": {"type": "string", "required": False},
        }
    })

    # Social Post Schema
    schema.define_schema("SocialPost", {
        "name": "SocialPost",
        "fields": {
            "post_id": {"type": "string", "required": True},
            "platform": {"type": "string", "required": True},
            "post_type": {"type": "string", "required": True},
            "text_headline": {"type": "string", "required": True},
            "text_body": {"type": "string", "required": False},
            "style_layout_key": {"type": "string", "required": True},
            "image_asset_name": {"type": "string", "required": True},
            "call_to_action": {"type": "string", "required": False},
            "posting_date": {"type": "string", "required": False},
            "status": {"type": "string", "required": True},  # draft, approved, scheduled
        }
    })

    # Layout Template Schema
    schema.define_schema("LayoutTemplate", {
        "name": "LayoutTemplate",
        "fields": {
            "layout_key": {"type": "string", "required": True},
            "platform": {"type": "string", "required": True},
            "format": {"type": "string", "required": True},
            "text_overlay": {"type": "object", "required": False},
            "brand_logo": {"type": "object", "required": False},
            "color_palette": {"type": "array", "required": False},
        }
    })

    # Brief Entity Schema (for briefing engine)
    schema.define_schema("Brief", {
        "name": "Brief",
        "fields": {
            "id": {"type": "string", "required": True},
            "content": {"type": "string", "required": True},
            "data": {"type": "object", "required": True},
        }
    })


# Initialize schemas on module import
# This ensures schemas are available when any module imports from agency_toolkit
define_agency_schemas()
