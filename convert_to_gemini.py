import os
import re
import json
import shutil
from pathlib import Path

# Define root and output directories
ROOT_DIR = Path(__file__).parent
SUPERCLAUDE_DIR = ROOT_DIR / "SuperClaude"
OUTPUT_DIR = ROOT_DIR / "gemini_cli_extension"
OUTPUT_COMMANDS_DIR = OUTPUT_DIR / "commands"

# --- Helper function to parse YAML frontmatter ---
def parse_frontmatter(content):
    """
    A simple regex-based parser for YAML frontmatter.
    Extracts 'name' and 'description'.
    """
    name_match = re.search(r"^name:\s*['\"]?(.+?)['\"]?$", content, re.MULTILINE)
    desc_match = re.search(r"^description:\s*['\"]?(.+?)['\"]?$", content, re.MULTILINE)

    name = name_match.group(1) if name_match else None
    description = desc_match.group(1) if desc_match else "No description available."

    return name, description

# --- Main conversion logic for commands ---
def convert_command_to_toml(md_path: Path):
    """Converts a single SuperClaude command .md file to a .toml file."""
    try:
        content = md_path.read_text(encoding="utf-8")

        name, description = parse_frontmatter(content)

        if not name:
            print(f"  - Skipping {md_path.name}: 'name' not found in frontmatter.")
            return

        # Add the warning message
        warning_message = (
            f"[WARNING] This command was automatically converted from a claudeCode prompt. "
            f"It may not function perfectly with gemini-cli. The original command was /sc:{name}."
        )

        prompt_content = f"{warning_message}\n\n{content}"

        # Escape for TOML multiline string
        description_escaped = description.replace('"', '\\"')

        # Using f-string with triple quotes for the prompt content itself
        # This is generally safe in Python and more readable than escaping all newlines.
        toml_content = f'''description = "{description_escaped}"
prompt = """
{prompt_content}
"""
'''

        # Determine output path, preserving subdirectories
        relative_path = md_path.relative_to(SUPERCLAUDE_DIR / "Commands")
        output_path = (OUTPUT_COMMANDS_DIR / relative_path).with_suffix(".toml")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(toml_content.strip(), encoding="utf-8")

        print(f"  - Converted command: {md_path.relative_to(ROOT_DIR)} -> {output_path.relative_to(ROOT_DIR)}")

    except Exception as e:
        print(f"  - Error converting {md_path.name}: {e}")

# --- Logic for context generation ---
def generate_main_context_file():
    """Generates the main GEMINI.md context file from Core, Modes, and Agents."""
    print("\nGenerating main GEMINI.md context file...")
    context_parts = []

    context_dirs = {
        "Core Principles": SUPERCLAUDE_DIR / "Core",
        "Available Modes": SUPERCLAUDE_DIR / "Modes",
        "Available Agents": SUPERCLAUDE_DIR / "Agents"
    }

    for title, directory in context_dirs.items():
        if directory.exists():
            context_parts.append(f"# {title}\n{'='*len(title)}\n")
            # Find md files, excluding __init__.py if it's treated as one
            md_files = [p for p in sorted(directory.glob("**/*.md")) if p.is_file() and p.name != "__init__.py"]
            for md_file in md_files:
                try:
                    content = md_file.read_text(encoding="utf-8")
                    context_parts.append(f"## Context from {md_file.name}\n\n{content}\n\n---\n")
                    print(f"  - Added context from: {md_file.relative_to(ROOT_DIR)}")
                except Exception as e:
                    print(f"  - Error reading context from {md_file.name}: {e}")

    output_path = OUTPUT_DIR / "GEMINI.md"
    output_path.write_text("\n".join(context_parts), encoding="utf-8")
    print(f"\nSuccessfully created {output_path.relative_to(ROOT_DIR)}")

# --- Logic for extension config generation ---
def generate_extension_config():
    """Generates the gemini-extension.json file."""
    print("\nGenerating gemini-extension.json...")
    config = {
        "name": "superclaude-for-gemini",
        "version": "1.0.0",
        "contextFileName": "GEMINI.md"
    }
    output_path = OUTPUT_DIR / "gemini-extension.json"
    output_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print(f"Successfully created {output_path.relative_to(ROOT_DIR)}")


def main():
    """Main function to run the full conversion."""
    print("Starting full conversion to gemini-cli extension...")

    # Clean and create output directory
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Convert all commands
    print("\nConverting all commands from SuperClaude/Commands...")
    commands_dir = SUPERCLAUDE_DIR / "Commands"
    if commands_dir.exists():
        md_files = [p for p in sorted(commands_dir.glob("**/*.md")) if p.is_file() and p.name != "__init__.py"]
        print(f"Found {len(md_files)} command files to convert.")
        for md_file in md_files:
            convert_command_to_toml(md_file)
    else:
        print(f"Warning: Commands directory not found at {commands_dir}")

    # 2. Generate main GEMINI.md
    generate_main_context_file()

    # 3. Generate gemini-extension.json
    generate_extension_config()

    print("\n-----------------------------------------")
    print("Full conversion finished successfully.")
    print(f"Check the '{OUTPUT_DIR}' directory for the complete gemini-cli extension.")
    print("To install, you would typically run:")
    print(f"gemini extensions install --path ./{OUTPUT_DIR.name}")
    print("-----------------------------------------")


if __name__ == "__main__":
    main()
