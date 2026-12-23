#####################################################################################
# SECTION 1 - METADATA & IMPORTS
#####################################################################################

"""
Governance, Risk, & Policy Automated Date-Time Group (DTG) Updater

Purpose: Detect modified source Markdown (.md and .md.j2) files via Git and
         update their YAML frontmatter 'last_reviewed' date to YYYY-MM-DD.
"""

# Imports:
import re
import subprocess
from datetime import datetime
from pathlib import Path

#####################################################################################
# SECTION 2 - GLOBAL VARIABLES
#####################################################################################

SCRIPT_DIR = Path(__file__).resolve().parent            # Points to Automation/GRC_Doc_Build/
REPO_ROOT = SCRIPT_DIR.parent.parent                    # Points to homelab-private root

#####################################################################################
# SECTION 3 - HELPER FUNCTIONS
#####################################################################################

def get_modified_source_files(root_dir: Path = REPO_ROOT) -> list[Path]:
    """Return relative paths of modified or untracked .md and .md.j2 source files."""
    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=root_dir,
        capture_output=True,
        text=True,
        check=True,
    )

    modified: list[Path] = []
    for line in result.stdout.splitlines():
        if len(line) < 4:
            continue

        # Handle rename entries ("R  old -> new") or standard status (" M path")
        raw_path = line[3:].split(" -> ")[-1].strip().strip('"')
        rel_path = Path(raw_path)

        if not rel_path.name.endswith((".md", ".md.j2")):
            continue

        # Skip generated .md files if a .md.j2 source template exists
        full_path = root_dir / rel_path
        if rel_path.suffix == ".md" and (full_path.parent / f"{full_path.name}.j2").exists():
            continue

        if full_path.exists():
            modified.append(rel_path)

    return modified


def stamp_last_reviewed(file_path: Path, date_str: str) -> bool:
    """Update 'last_reviewed' inside YAML frontmatter without altering formatting."""
    text = file_path.read_text(encoding="utf-8")

    # Match the first YAML frontmatter block (even if preceded by Jinja {%- set -%} lines)
    fm_match = re.search(r"(^---\s*\n)(.*?)(\n---\s*\n)", text, re.DOTALL | re.MULTILINE)
    if not fm_match:
        return False

    fm_body = fm_match.group(2)
    updated_body, count = re.subn(
        r"^last_reviewed:\s*.*$",
        f"last_reviewed: {date_str}",
        fm_body,
        count=1,
        flags=re.MULTILINE,
    )

    if count == 0 or updated_body == fm_body:
        return False

    new_text = text[:fm_match.start(2)] + updated_body + text[fm_match.end(2):]
    file_path.write_text(new_text, encoding="utf-8")
    return True

#####################################################################################
# SECTION 4 - ORCHESTRATION
#####################################################################################

def update_dtg(root_dir: Path = REPO_ROOT) -> None:
    """Stamp today's YYYY-MM-DD date onto modified source documentation files."""
    today = datetime.now().strftime("%Y-%m-%d")
    source_files = get_modified_source_files(root_dir)

    updated_count = 0
    for rel_file in source_files:
        if stamp_last_reviewed(root_dir / rel_file, today):
            print(f"[DTG] Updated last_reviewed -> {today}: {rel_file.as_posix()}")
            updated_count += 1

    if updated_count == 0:
        print("[DTG] No modified frontmatter dates required updating.")


def main() -> None:
    """Standalone execution entry point."""
    update_dtg(REPO_ROOT)

#####################################################################################
# SECTION 5 - ENTRY POINT
#####################################################################################

if __name__ == "__main__":
    main()
