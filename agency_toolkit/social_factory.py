"""
Social Media Factory Module

Generates social media posts by composing images + text overlays.
Uses Genesis Core for entity management and data persistence.

Key Genesis Core imports:
- entity: For creating social post entities
- storage: For persisting post metadata
"""

from pathlib import Path
from genesis_core import entity, storage
import csv
import json
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Optional


def generate_social_posts(
    campaign_csv_path: Path,
    layout_templates_path: Path,
    image_log_path: Path,
    output_dir: Path
) -> List[dict]:
    """
    Generate social media posts from campaign CSV.

    This function:
    1. Reads campaign CSV (one row = one social post)
    2. Reads layout templates JSON
    3. Reads image output log to resolve image assets
    4. For each row: creates SocialPost entity, composes image+text, stores result
    5. Writes social output log CSV

    Uses Genesis Core:
    - entity.create_entity() for social post entities
    - storage.store() for persisting results

    Args:
        campaign_csv_path: Path to social campaign CSV
        layout_templates_path: Path to layout templates JSON
        image_log_path: Path to image output log CSV (from image_engine)
        output_dir: Directory where composed posts should be saved

    Returns:
        List of SocialPost entities with generation results

    Campaign CSV Format:
        post_id,platform,post_type,text_headline,text_body,style_layout_key,image_asset_name,call_to_action,posting_date
        POST001,Instagram,feed,Summer Sale,Save 20%,insta_story,hero_image,Shop Now,2025-06-01

    Layout Templates JSON Format:
        {
            "insta_story": {
                "platform": "Instagram",
                "format": "story",
                "text_overlay": {...},
                "brand_logo": {...}
            }
        }
    """
    # Validate inputs
    if not campaign_csv_path.exists():
        raise FileNotFoundError(f"Campaign CSV not found: {campaign_csv_path}")
    if not layout_templates_path.exists():
        raise FileNotFoundError(f"Layout templates not found: {layout_templates_path}")
    if not image_log_path.exists():
        raise FileNotFoundError(f"Image log not found: {image_log_path}")

    # Load data
    with open(campaign_csv_path) as f:
        campaign_data = list(csv.DictReader(f))

    with open(layout_templates_path) as f:
        layout_templates = json.load(f)

    # Build image lookup map from image log
    image_lookup = {}
    with open(image_log_path) as f:
        for row in csv.DictReader(f):
            image_lookup[row["output_name"]] = row

    if not campaign_data:
        raise ValueError(f"Campaign CSV is empty: {campaign_csv_path}")

    results = []
    output_dir.mkdir(parents=True, exist_ok=True)

    for row in campaign_data:
        print(f"📱 Processing post: {row['post_id']} - {row['platform']}")

        # Create post entity using Genesis Core
        post = entity.create_entity("SocialPost", {
            "post_id": row["post_id"],
            "platform": row["platform"],
            "post_type": row["post_type"],
            "text_headline": row["text_headline"],
            "text_body": row.get("text_body", ""),
            "style_layout_key": row["style_layout_key"],
            "image_asset_name": row["image_asset_name"],
            "call_to_action": row.get("call_to_action", ""),
            "posting_date": row.get("posting_date", ""),
            "status": "draft",
        })

        # Resolve image asset
        image_entry = image_lookup.get(row["image_asset_name"])
        if not image_entry:
            print(f"  ❌ Image not found: {row['image_asset_name']} - Skipping")
            post["data"]["status"] = "failed"
            storage.store(post["id"], post)
            results.append(post)
            continue

        # Parse image paths
        image_paths_str = image_entry.get("file_locations", "")
        if not image_paths_str:
            print(f"  ❌ No image files for: {row['image_asset_name']} - Skipping")
            post["data"]["status"] = "failed"
            storage.store(post["id"], post)
            results.append(post)
            continue

        image_paths = [p.strip() for p in image_paths_str.split("|")]
        if not image_paths or not image_paths[0]:
            print(f"  ❌ Invalid image paths - Skipping")
            post["data"]["status"] = "failed"
            storage.store(post["id"], post)
            results.append(post)
            continue

        # Use first image from batch
        source_image_path = Path(image_paths[0])
        if not source_image_path.exists():
            print(f"  ❌ Image file not found: {source_image_path} - Skipping")
            post["data"]["status"] = "failed"
            storage.store(post["id"], post)
            results.append(post)
            continue

        # Get layout template
        layout = layout_templates.get(row["style_layout_key"])
        if not layout:
            print(f"  ❌ Layout not found: {row['style_layout_key']} - Skipping")
            post["data"]["status"] = "failed"
            storage.store(post["id"], post)
            results.append(post)
            continue

        # Compose post
        output_file = output_dir / f"{row['platform']}_{row['post_id']}.png"
        print(f"  🎨 Composing: {source_image_path.name} -> {output_file.name}")

        try:
            compose_post(
                image_path=source_image_path,
                text_data={
                    "headline": row["text_headline"],
                    "body": row.get("text_body", ""),
                    "cta": row.get("call_to_action", "")
                },
                layout=layout,
                output_path=output_file
            )

            # Update entity with success
            post["data"]["output_file"] = str(output_file.absolute())
            post["data"]["source_image"] = str(source_image_path)
            post["data"]["status"] = "approved"
            print(f"  ✅ Post created: {output_file.name}\n")

        except Exception as e:
            print(f"  ❌ Composition failed: {e}\n")
            post["data"]["status"] = "failed"
            post["data"]["error"] = str(e)

        # Store using Genesis Core
        storage.store(post["id"], post)
        results.append(post)

    # Write output log
    log_path = output_dir.parent / "social_output_log.csv"
    write_social_output_log(results, log_path)
    print(f"📊 Output log written to: {log_path}")

    return results


def compose_post(
    image_path: Path,
    text_data: Dict[str, str],
    layout: Dict,
    output_path: Path
) -> None:
    """
    Compose image with text overlay based on layout template.

    This is a simplified implementation. A production version would:
    - Support complex layouts with multiple text zones
    - Handle brand logos and graphics
    - Apply color palettes from templates
    - Support custom fonts
    - Handle text wrapping and sizing

    Args:
        image_path: Path to source image
        text_data: Dictionary with headline, body, cta
        layout: Layout template dictionary
        output_path: Path where composed image should be saved

    Raises:
        IOError: If image cannot be loaded or saved
        Exception: If composition fails
    """
    # Load base image
    img = Image.open(image_path)

    # Convert to RGBA if needed (for transparency support)
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    # Create drawing context
    draw = ImageDraw.Draw(img)

    # Try to load a nice font, fall back to default if not available
    try:
        # Try common system font paths
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:\\Windows\\Fonts\\arial.ttf",
        ]
        font = None
        for font_path in font_paths:
            if Path(font_path).exists():
                font = ImageFont.truetype(font_path, 60)
                break
        if not font:
            font = ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    # Get text overlay config from layout (with defaults)
    text_config = layout.get("text_overlay", {})
    text_color = text_config.get("color", "white")
    text_position = text_config.get("position", "bottom")

    # Calculate text position
    img_width, img_height = img.size

    if text_position == "top":
        y_position = 50
    elif text_position == "center":
        y_position = img_height // 2 - 50
    else:  # bottom
        y_position = img_height - 150

    x_position = 50

    # Draw headline with shadow for better readability
    headline = text_data.get("headline", "")
    if headline:
        # Draw shadow
        draw.text((x_position + 2, y_position + 2), headline, fill="black", font=font)
        # Draw text
        draw.text((x_position, y_position), headline, fill=text_color, font=font)

    # Draw body text if present (smaller font)
    body = text_data.get("body", "")
    if body:
        try:
            body_font = ImageFont.truetype(font.path, 40) if hasattr(font, 'path') else font
        except:
            body_font = font

        body_y = y_position + 80
        draw.text((x_position + 2, body_y + 2), body, fill="black", font=body_font)
        draw.text((x_position, body_y), body, fill=text_color, font=body_font)

    # Save composed image
    img.save(output_path, "PNG")


def write_social_output_log(results: List[dict], output_path: Path) -> None:
    """
    Write social post generation log CSV.

    Creates a CSV file documenting all generated social posts for tracking.

    Args:
        results: List of SocialPost entities
        output_path: Path where log CSV should be written

    CSV Format:
        post_id,platform,post_type,output_file_location,status
        POST001,Instagram,feed,/path/Instagram_POST001.png,approved
    """
    with open(output_path, "w", newline="") as f:
        fieldnames = [
            "post_id",
            "platform",
            "post_type",
            "output_file_location",
            "status"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for result in results:
            writer.writerow({
                "post_id": result["data"]["post_id"],
                "platform": result["data"]["platform"],
                "post_type": result["data"]["post_type"],
                "output_file_location": result["data"].get("output_file", ""),
                "status": result["data"]["status"],
            })


def get_social_post(post_id: str) -> dict:
    """
    Retrieve social post by ID using Genesis Core storage.

    Args:
        post_id: Post identifier

    Returns:
        SocialPost entity from Genesis Core

    Raises:
        KeyError: If post doesn't exist
    """
    return storage.retrieve(f"SocialPost_{post_id}")
