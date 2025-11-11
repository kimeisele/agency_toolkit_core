"""
Agency Toolkit CLI

Command-line interface for all agency operations.
Uses Typer for beautiful, user-friendly commands.

All commands use Genesis Core through the agency_toolkit modules.
"""

import typer
from pathlib import Path
import json
from typing import Optional

# Import agency modules (which use Genesis Core)
from . import project_manager, briefing_engine, image_engine, social_factory
from .schemas import define_agency_schemas

# Create Typer app
app = typer.Typer(
    name="agency",
    help="Agency Toolkit - Production-ready agency workflow automation built on Genesis Core",
    add_completion=False,
)

# Initialize schemas on module load
define_agency_schemas()


@app.command()
def init_project(
    project_json: Path = typer.Argument(..., help="Path to project.json"),
    config_json: Path = typer.Argument(..., help="Path to config.json"),
    base_path: Path = typer.Option(".", help="Base directory for project")
):
    """
    Initialize a new agency project.

    Creates project entity and folder structure using Genesis Core.

    Example:
        agency init-project examples/acme_spring_2025/project.json examples/acme_spring_2025/config.json
    """
    typer.echo("🚀 Creating project...")

    # Validate inputs
    if not project_json.exists():
        typer.echo(f"❌ Error: Project file not found: {project_json}", err=True)
        raise typer.Exit(1)
    if not config_json.exists():
        typer.echo(f"❌ Error: Config file not found: {config_json}", err=True)
        raise typer.Exit(1)

    try:
        # Load config
        with open(config_json) as f:
            config = json.load(f)

        # Create project using Genesis Core
        project = project_manager.create_project(project_json)
        project_id = project["data"]["project_id"]

        typer.echo(f"✅ Project '{project_id}' created")

        # Setup folder structure
        folders = project_manager.setup_folder_structure(
            project_id,
            config["folders_to_create"],
            base_path
        )

        typer.echo(f"📁 Created {len(folders)} folders:")
        for folder in folders.keys():
            typer.echo(f"   • {folder}")

        typer.echo(f"\n✨ Project initialization complete!")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def generate_brief(
    template: Path = typer.Argument(..., help="Path to brief template (.md)"),
    data_csv: Path = typer.Argument(..., help="Path to brief data CSV"),
    output: Path = typer.Argument(..., help="Output path for generated brief")
):
    """
    Generate campaign brief from template + CSV data.

    Example:
        agency generate-brief template.md data.csv output/brief.md
    """
    typer.echo("📝 Generating brief...")

    try:
        result = briefing_engine.generate_brief(template, data_csv, output)
        typer.echo(f"✅ Brief saved to: {result}")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def generate_images(
    batch_csv: Path = typer.Argument(..., help="Path to image batch CSV"),
    style_templates: Path = typer.Argument(..., help="Path to style templates JSON"),
    output_dir: Path = typer.Argument(..., help="Output directory for images")
):
    """
    Generate images from batch CSV using Pollinations.ai API.

    Example:
        agency generate-images batch.csv styles.json output/images/
    """
    typer.echo("🎨 Generating images...")
    typer.echo(f"📂 Output directory: {output_dir}\n")

    try:
        results = image_engine.generate_image_batch(
            batch_csv,
            style_templates,
            output_dir
        )

        # Summary
        total_images = sum(r["data"].get("generated_count", 0) for r in results)
        successful_batches = sum(1 for r in results if r["data"]["status"] == "generated")

        typer.echo(f"\n📊 Summary:")
        typer.echo(f"   • Batches processed: {len(results)}")
        typer.echo(f"   • Successful batches: {successful_batches}")
        typer.echo(f"   • Total images generated: {total_images}")
        typer.echo(f"\n✅ Image generation complete!")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def generate_social(
    campaign_csv: Path = typer.Argument(..., help="Path to social campaign CSV"),
    layout_templates: Path = typer.Argument(..., help="Path to layout templates JSON"),
    image_log: Path = typer.Argument(..., help="Path to image output log CSV"),
    output_dir: Path = typer.Argument(..., help="Output directory for social posts")
):
    """
    Generate social media posts by composing images + text.

    Example:
        agency generate-social campaign.csv layouts.json image_log.csv output/social/
    """
    typer.echo("📱 Generating social posts...")
    typer.echo(f"📂 Output directory: {output_dir}\n")

    try:
        results = social_factory.generate_social_posts(
            campaign_csv,
            layout_templates,
            image_log,
            output_dir
        )

        # Summary
        successful_posts = sum(1 for r in results if r["data"]["status"] == "approved")

        typer.echo(f"\n📊 Summary:")
        typer.echo(f"   • Posts processed: {len(results)}")
        typer.echo(f"   • Successful posts: {successful_posts}")
        typer.echo(f"\n✅ Social post generation complete!")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def run_full_pipeline(
    project_dir: Path = typer.Argument(..., help="Project directory with all input files")
):
    """
    Run complete agency pipeline: init → brief → images → social.

    The project directory must contain:
    - project.json
    - config.json
    - briefing_template.md
    - briefing_data.csv
    - image_batch.csv
    - style_templates.json
    - social_campaign.csv
    - layout_templates.json

    Example:
        agency run-full-pipeline examples/acme_spring_2025/
    """
    typer.echo("🎯 Running full agency pipeline...\n")
    typer.echo("=" * 60)

    if not project_dir.exists():
        typer.echo(f"❌ Error: Project directory not found: {project_dir}", err=True)
        raise typer.Exit(1)

    try:
        # Step 1: Init project
        typer.echo("\n📍 Step 1/4: Initializing project...")
        typer.echo("-" * 60)
        init_project(
            project_json=project_dir / "project.json",
            config_json=project_dir / "config.json",
            base_path=project_dir
        )

        # Step 2: Generate brief
        typer.echo("\n📍 Step 2/4: Generating brief...")
        typer.echo("-" * 60)
        generate_brief(
            template=project_dir / "briefing_template.md",
            data_csv=project_dir / "briefing_data.csv",
            output=project_dir / "01_Brief" / "brief.md"
        )

        # Step 3: Generate images
        typer.echo("\n📍 Step 3/4: Generating images...")
        typer.echo("-" * 60)
        generate_images(
            batch_csv=project_dir / "image_batch.csv",
            style_templates=project_dir / "style_templates.json",
            output_dir=project_dir / "02_Assets" / "Images"
        )

        # Step 4: Generate social posts
        typer.echo("\n📍 Step 4/4: Generating social posts...")
        typer.echo("-" * 60)
        generate_social(
            campaign_csv=project_dir / "social_campaign.csv",
            layout_templates=project_dir / "layout_templates.json",
            image_log=project_dir / "image_output_log.csv",
            output_dir=project_dir / "03_Output" / "Social_Posts"
        )

        # Done!
        typer.echo("\n" + "=" * 60)
        typer.echo("🎉 Full pipeline completed successfully!")
        typer.echo("=" * 60)

    except Exception as e:
        typer.echo(f"\n❌ Pipeline failed: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def version():
    """Show Agency Toolkit version."""
    from . import __version__
    typer.echo(f"Agency Toolkit v{__version__}")
    typer.echo("Built on Genesis Core")


@app.command()
def info():
    """Show information about Agency Toolkit."""
    typer.echo("🎯 Agency Toolkit")
    typer.echo("")
    typer.echo("Production-ready agency workflow automation")
    typer.echo("Built on Genesis Core for robust data management")
    typer.echo("")
    typer.echo("Modules:")
    typer.echo("  • Project Manager - Project setup & folder structure")
    typer.echo("  • Briefing Engine - Brief generation from templates")
    typer.echo("  • Image Engine - AI image generation with Pollinations.ai")
    typer.echo("  • Social Factory - Social media post composition")
    typer.echo("")
    typer.echo("For help: agency --help")
    typer.echo("Documentation: https://github.com/kimeisele/agency_toolkit_core")


if __name__ == "__main__":
    app()
