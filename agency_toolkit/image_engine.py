"""
Image Engine Module

Generates images from batch CSV + style templates.
Uses Genesis Core for workflow management and entity handling.

Key Genesis Core imports:
- entity: For creating image task entities
- storage: For persisting image metadata
- validation: For data validation (if needed)
"""

from pathlib import Path
from genesis_core import entity, storage
import csv
import json
import requests
from typing import List, Dict, Optional
from urllib.parse import quote


def generate_image_batch(
    batch_csv_path: Path,
    style_templates_path: Path,
    output_dir: Path
) -> List[dict]:
    """
    Generate images from batch CSV.

    This function:
    1. Reads image batch CSV (multiple rows, each = batch)
    2. Reads style templates JSON
    3. For each row: creates ImageBatch entity, generates images, stores results
    4. Writes output log CSV

    Uses Genesis Core:
    - entity.create_entity() for image task entities
    - storage.store() for persisting results

    Args:
        batch_csv_path: Path to image batch CSV
        style_templates_path: Path to style templates JSON
        output_dir: Directory where images should be saved

    Returns:
        List of ImageBatch entities with generation results

    CSV Format:
        image_id,output_name,base_prompt,style_key,quantity,notes
        IMG001,hero_image,sunset beach,photorealistic,3,Main hero
        IMG002,product_shot,coffee cup,minimalist,5,Product series

    Style Templates JSON Format:
        {
            "photorealistic": {
                "prompt_additions": "photorealistic, 8k, highly detailed",
                "aspect_ratio": "16:9",
                "provider": "pollinations"
            }
        }
    """
    # Validate inputs
    if not batch_csv_path.exists():
        raise FileNotFoundError(f"Batch CSV not found: {batch_csv_path}")
    if not style_templates_path.exists():
        raise FileNotFoundError(f"Style templates not found: {style_templates_path}")

    # Load style templates
    with open(style_templates_path) as f:
        style_templates = json.load(f)

    # Read batch CSV
    with open(batch_csv_path) as f:
        reader = csv.DictReader(f)
        batch_rows = list(reader)

    if not batch_rows:
        raise ValueError(f"Batch CSV is empty: {batch_csv_path}")

    results = []
    output_dir.mkdir(parents=True, exist_ok=True)

    for row in batch_rows:
        print(f"🎨 Processing batch: {row['image_id']} - {row['output_name']}")

        # Create image task entity using Genesis Core
        image_task = entity.create_entity("ImageBatch", {
            "image_id": row["image_id"],
            "output_name": row["output_name"],
            "base_prompt": row["base_prompt"],
            "style_key": row["style_key"],
            "quantity": int(row["quantity"]),
            "status": "pending",
            "notes": row.get("notes", ""),
        })

        # Get style template
        style = style_templates.get(row["style_key"])
        if not style:
            print(f"  ❌ Style not found: {row['style_key']} - Skipping")
            image_task["data"]["status"] = "failed"
            storage.store(image_task["id"], image_task)
            results.append(image_task)
            continue

        # Combine prompt with style
        full_prompt = f"{row['base_prompt']}, {style['prompt_additions']}"
        print(f"  📝 Prompt: {full_prompt[:80]}...")

        # Generate images
        generated_files = []
        quantity = int(row["quantity"])

        for i in range(quantity):
            print(f"  🖼️  Generating image {i+1}/{quantity}...")

            image_data = call_pollinations_api(
                prompt=full_prompt,
                aspect_ratio=style.get("aspect_ratio", "1:1")
            )

            if image_data:
                filename = f"{row['output_name']}_{i+1:03d}.png"
                file_path = output_dir / filename
                with open(file_path, "wb") as f:
                    f.write(image_data)
                generated_files.append(str(file_path.absolute()))
                print(f"     ✅ Saved: {filename}")
            else:
                print(f"     ❌ Failed to generate image {i+1}")

        # Update entity with results
        image_task["data"]["status"] = "generated" if generated_files else "failed"
        image_task["data"]["generated_files"] = generated_files
        image_task["data"]["generated_count"] = len(generated_files)

        # Store result using Genesis Core
        storage.store(image_task["id"], image_task)
        results.append(image_task)

        print(f"  ✅ Batch complete: {len(generated_files)}/{quantity} images generated\n")

    # Write output log
    log_path = output_dir.parent / "image_output_log.csv"
    write_image_output_log(results, log_path)
    print(f"📊 Output log written to: {log_path}")

    return results


def call_pollinations_api(
    prompt: str,
    aspect_ratio: str = "1:1",
    timeout: int = 30
) -> Optional[bytes]:
    """
    Call Pollinations.ai API to generate image.

    Pollinations.ai is a free API that generates images from text prompts.
    No API key required.

    Args:
        prompt: Text prompt for image generation
        aspect_ratio: Image aspect ratio (1:1, 16:9, 4:5, etc.)
        timeout: Request timeout in seconds

    Returns:
        Image data as bytes, or None if generation failed

    Example:
        >>> image_data = call_pollinations_api(
        ...     prompt="sunset beach, photorealistic",
        ...     aspect_ratio="16:9"
        ... )
        >>> if image_data:
        ...     with open("output.png", "wb") as f:
        ...         f.write(image_data)
    """
    # Convert aspect ratio to width/height
    aspect_ratios = {
        "1:1": (1024, 1024),
        "16:9": (1920, 1080),
        "9:16": (1080, 1920),
        "4:5": (1024, 1280),
        "5:4": (1280, 1024),
        "4:3": (1024, 768),
        "3:4": (768, 1024),
    }

    width, height = aspect_ratios.get(aspect_ratio, (1024, 1024))

    # Build Pollinations.ai URL
    encoded_prompt = quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}"

    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return response.content
        else:
            print(f"     ⚠️  API returned status {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        print(f"     ⚠️  API request timed out after {timeout}s")
        return None
    except Exception as e:
        print(f"     ⚠️  API Error: {e}")
        return None


def write_image_output_log(results: List[dict], output_path: Path) -> None:
    """
    Write image generation log CSV.

    Creates a CSV file documenting all generated images for tracking
    and downstream processing (e.g., by social media factory).

    Args:
        results: List of ImageBatch entities
        output_path: Path where log CSV should be written

    CSV Format:
        image_id,output_name,generated_images_count,file_locations,status
        IMG001,hero_image,3,/path/img1.png | /path/img2.png | /path/img3.png,generated
    """
    with open(output_path, "w", newline="") as f:
        fieldnames = [
            "image_id",
            "output_name",
            "generated_images_count",
            "file_locations",
            "status"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for result in results:
            writer.writerow({
                "image_id": result["data"]["image_id"],
                "output_name": result["data"]["output_name"],
                "generated_images_count": result["data"].get("generated_count", 0),
                "file_locations": " | ".join(result["data"].get("generated_files", [])),
                "status": result["data"]["status"],
            })


def get_image_batch(image_id: str) -> dict:
    """
    Retrieve image batch by ID using Genesis Core storage.

    Args:
        image_id: Image batch identifier

    Returns:
        ImageBatch entity from Genesis Core

    Raises:
        KeyError: If batch doesn't exist
    """
    return storage.retrieve(f"ImageBatch_{image_id}")
