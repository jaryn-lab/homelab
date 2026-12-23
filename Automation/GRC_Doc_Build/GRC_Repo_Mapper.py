#####################################################################################
# SECTION 1 - METADATA & IMPORTS
#####################################################################################

"""
Governance, Risk, & Policy Repository Mapper

Purpose: Parse rendered Markdown YAML frontmatter to build the GRC Master
         Document Registry and generate a sanitized ASCII repository tree.
"""

# Imports:
import re
from pathlib import Path
import yaml

#####################################################################################
# SECTION 2 - GLOBAL VARIABLES
#####################################################################################

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
PUBLIC_REPO_DIR = REPO_ROOT.parent / "homelab-test"

#####################################################################################
# SECTION 3 - HELPER FUNCTIONS
#####################################################################################

def parse_frontmatter(md_path: Path) -> dict:
    """Extract YAML frontmatter from a rendered Markdown file."""
    text = md_path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return {}
    return yaml.safe_load(match.group(1)) or {}


def _render_tree_nodes(current_node: dict, prefix: str = "") -> list[str]:
    """Recursively format nested directory dictionaries into ASCII tree lines."""
    # Sort folders first (dict values), then files alphabetically
    items = sorted(current_node.items(), key=lambda kv: (kv[1] is None, kv[0].lower()))
    lines: list[str] = []

    for idx, (name, child) in enumerate(items):
        is_last = (idx == len(items) - 1)
        connector = "└── " if is_last else "├── "
        display_name = f"{name}/" if isinstance(child, dict) else name
        lines.append(f"{prefix}{connector}{display_name}")

        if isinstance(child, dict):
            extension = "    " if is_last else "│   "
            lines.extend(_render_tree_nodes(child, prefix + extension))

    return lines

#####################################################################################
# SECTION 4 - ORCHESTRATION
#####################################################################################

def build_grc_registry(output_dir: Path) -> dict[str, list[dict]]:
    """Scan rendered GRC/*.md files in output_dir and group metadata by category."""
    grc_dir = output_dir / "GRC"
    registry: dict[str, list[dict]] = {}

    if not grc_dir.exists():
        return registry

    for md_file in grc_dir.rglob("*.md"):
        # Exclude the Master Registry README itself to prevent self-referencing
        if md_file.name == "README.md":
            continue

        meta = parse_frontmatter(md_file)
        if "doc_id" not in meta:
            continue

        meta["rel_path"] = md_file.relative_to(grc_dir).as_posix()
        category = str(meta.get("category", "uncategorized")).lower()
        registry.setdefault(category, []).append(meta)

    for docs in registry.values():
        docs.sort(key=lambda d: str(d.get("doc_id", "")))

    return registry


def build_repo_tree(exportable_files: list[Path], root_label: str = "homelab/") -> str:
    """Build a clean ASCII directory tree string from sanitized exportable files."""
    clean_paths: set[Path] = set()
    for rel_file in exportable_files:
        clean_path = rel_file.with_suffix("") if rel_file.suffix == ".j2" else rel_file
        clean_paths.add(clean_path)

    tree: dict = {}
    for path in sorted(clean_paths, key=lambda p: (len(p.parts), p.as_posix().lower())):
        node = tree
        for part in path.parts[:-1]:
            node = node.setdefault(part, {})
        node[path.parts[-1]] = None

    return "\n".join([root_label] + _render_tree_nodes(tree))


def main() -> None:
    """Standalone test runner to inspect the registry and tree against PUBLIC_REPO_DIR."""
    if not PUBLIC_REPO_DIR.exists():
        print(f"[Mapper] Target directory not found: {PUBLIC_REPO_DIR}")
        return

    registry = build_grc_registry(PUBLIC_REPO_DIR)
    print("--- Parsed GRC Registry Categories ---")
    for category, docs in registry.items():
        print(f"  {category}: {len(docs)} doc(s)")

    sample_files = [p.relative_to(PUBLIC_REPO_DIR) for p in PUBLIC_REPO_DIR.rglob("*") if p.is_file() and ".git" not in p.parts]
    print("\n--- Generated Repository Tree ---")
    print(build_repo_tree(sample_files, root_label=f"{PUBLIC_REPO_DIR.name}/"))

#####################################################################################
# SECTION 5 - ENTRY POINT
#####################################################################################

if __name__ == "__main__":
    main()
