#####################################################################################
# SECTION 1 - METADATA & IMPORTS
#####################################################################################

"""
Governance, Risk, & Policy Automated Public Documentation Generative Script

Purpose: Discover non-private files, load YAML variables, render the file,
         and copy them to a target directory
"""
# Imports:
import os
import shutil
from pathlib import Path
import yaml
import pathspec
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from GRC_Repo_Mapper import build_grc_registry, build_repo_tree
from GRC_Update_DTG import update_dtg 

#####################################################################################
# SECTION 2 - GLOBAL VARIABLES
#####################################################################################

#: Paths relative to Automation/ 
SCRIPT_DIR = Path(__file__).resolve().parent            # Points to Automation/
REPO_ROOT = SCRIPT_DIR.parent.parent                    # Points to homelab-private root
PUBLIC_REPO_DIR = REPO_ROOT.parent / "homelab"     # Points to homelab-test root


PRIVATE_ONLY = {
    ".git",
    "vars_master.yml",
    "vars_piv.yml",
    "RUN-006_tailscale.md.j2"
}

#####################################################################################
# SECTION 3 - HELPER FUNCTIONS
#####################################################################################

def load_gitignore_spec(root_dir: Path = REPO_ROOT) -> pathspec.PathSpec:
    """Parse .gitignore rules into a PathSpec matcher."""
    gitignore = root_dir / ".gitignore"
    lines = gitignore.read_text(encoding="utf-8").splitlines() if gitignore.exists() else []
    return pathspec.PathSpec.from_lines("gitwildmatch", lines)

def clean_public_dir(output_dir: Path):
    """Wipe old files in public repo while preserving .git."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for item in output_dir.iterdir():
        if item.name == ".git":
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

def load_context(vars_path: Path, mode: str) -> dict:
    """Load flat YAML context directly for Jinja2 rendering."""
    context = yaml.safe_load(vars_path.read_text(encoding="utf-8")) or {}

    # Inject "is_public" attribute for .j2 file to reference. If mode == public, "is_public" == True
    context["is_public"] = (mode == "public")
    return context

def get_export_files(spec: pathspec.PathSpec, root_dir: Path = REPO_ROOT) -> list[Path]:
    """Walk root_dir and return relative paths excluding PRIVATE_ONLY and .gitignore matches."""
    exportable: list[Path] = []
    for root, dirs, files in os.walk(root_dir):
        rel_root = Path(root).relative_to(root_dir)
        dirs[:] = [
            d for d in dirs
            if d not in PRIVATE_ONLY and not spec.match_file((rel_root / d).as_posix() + "/")
        ]
        for file in files:
            rel_file = rel_root / file
            if file not in PRIVATE_ONLY and not spec.match_file(rel_file.as_posix()):
                exportable.append(rel_file)
    return exportable


def process_file(env: Environment, rel_file: Path, output_dir: Path, context: dict, mode: str, is_in_place: bool) -> None:
    """Render a .j2 template or copy a static asset to output_dir."""
    src_file = REPO_ROOT / rel_file
    if rel_file.suffix == ".j2":
        dest = output_dir / rel_file.with_suffix("")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(env.get_template(rel_file.as_posix()).render(context), encoding="utf-8")
        print(f"[{mode}] Rendered: {dest.relative_to(output_dir)}")
    elif not is_in_place and not (src_file.parent / f"{src_file.name}.j2").exists():
        dest = output_dir / rel_file
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dest)


#####################################################################################
# SECTION 4 - ORCHESTRATION
#####################################################################################

def build_docs(vars_filename: str, mode: str, output_dir: Path) -> None:
    """Orchestrate ignore filtering, variable loading, and template/asset export."""
    spec = load_gitignore_spec()
    context = load_context(SCRIPT_DIR / vars_filename, mode)
    is_in_place = (output_dir.resolve() == REPO_ROOT.resolve())

    if not is_in_place:
        clean_public_dir(output_dir)

    env = Environment(
        loader=FileSystemLoader(REPO_ROOT),
        keep_trailing_newline=True,
        undefined=StrictUndefined,
    )

    registry_template = Path("GRC/README.md.j2")
    exportable_files = get_export_files(spec)
    context["repo_tree"] = build_repo_tree(exportable_files, root_label=f"{output_dir.name}/")

    # Pass 1: Render/copy all files except the Master Registry
    for rel_file in exportable_files:
        if rel_file == registry_template:
            continue
        process_file(env, rel_file, output_dir, context, mode, is_in_place)

    # Pass 2: Build registry from rendered GRC docs and render GRC/README.md.j2
    if registry_template in exportable_files:
        context["grc_registry"] = build_grc_registry(output_dir)
        process_file(env, registry_template, output_dir, context, mode, is_in_place)


def main() -> None:
    """Run the primary private and public documentation build stages."""
    print("--- 0. Updating Modified Document DTGs ---")
    update_dtg(REPO_ROOT)

    print("\n--- 1. Rendering In-Place Private Docs ---")
    build_docs("vars_piv_secrets.yml", "private", REPO_ROOT)

    print("\n--- 2. Building Sanitized Public Repo ---")
    build_docs("vars_pub_secrets.yml", "public", PUBLIC_REPO_DIR)
    print("\nPublic repository sync complete.")

#####################################################################################
# SECTION 5 - ENTRY POINT
#####################################################################################

if __name__ == "__main__":
    main()

