import os
import shutil
from pathlib import Path
import yaml
import pathspec
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from GRC_Update_DTG import update_dtg

# Paths relative to Automation/
SCRIPT_DIR = Path(__file__).resolve().parent # Points to Automation/
REPO_ROOT = SCRIPT_DIR.parent.parent  # Points to homelab-private root
PUBLIC_REPO_DIR = REPO_ROOT.parent / "homelab" # Points to homelat-test root

# SCRIPT_DIR = Path(__file__).resolve().parent
# REPO_ROOT = SCRIPT_DIR.parent.parent  # Points to homelab-private root
# PUBLIC_OUT_DIR = REPO_ROOT.parent / "homelab"
# Tracked in private repo, but NEVER exported to public repo
PRIVATE_ONLY = {
    ".git",
    "vars_master.yml",
    "vars_piv.yml"
}

def load_gitignore_spec() -> pathspec.PathSpec:
    gitignore = REPO_ROOT / ".gitignore"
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

# def load_context(vars_path: Path, mode: str) -> dict:
#     """Flatten {'private': x, 'public': y} pairs into a single dict for Jinja2."""
#     raw = yaml.safe_load(vars_path.read_text(encoding="utf-8"))

#     def extract(node):
#         if isinstance(node, dict):
#             if mode == "public" and node.get("public_visible") is False:
#                 return None
#             if "private" in node or "public" in node:
#                 return node.get(mode, "BAD REFERENCE")
#             return {
#                 k: v for k, v in ((k, extract(v)) for k, v in node.items())
#                 if v is not None
#             }
#         return node

#     context = extract(raw)
#     context["is_public"] = (mode == "public")
#     return context

def load_context(vars_path: Path, mode: str) -> dict:
    """Load flat YAML context directly for Jinja2 rendering."""
    context = yaml.safe_load(vars_path.read_text(encoding="utf-8")) or {}
    context["is_public"] = (mode == "public")
    return context



def build_docs(vars_filename: str, mode: str, output_dir: Path):
    spec = load_gitignore_spec()
    vars_path = SCRIPT_DIR / vars_filename
    context = load_context(vars_path, mode) #yaml.safe_load(vars_path.read_text(encoding="utf-8"))
    
    is_in_place = (output_dir.resolve() == REPO_ROOT.resolve())

    if not is_in_place:
        clean_public_dir(output_dir)

    env = Environment(loader=FileSystemLoader(REPO_ROOT), keep_trailing_newline=True, undefined=StrictUndefined,)

    for root, dirs, files in os.walk(REPO_ROOT):
        rel_root = Path(root).relative_to(REPO_ROOT)

        dirs[:] = [
            d for d in dirs
            if d not in PRIVATE_ONLY and not spec.match_file((rel_root / d).as_posix() + "/")
        ]

        for file in files:
            rel_file = rel_root / file
            if file in PRIVATE_ONLY or spec.match_file(rel_file.as_posix()):
                continue

            src_file = Path(root) / file

            if file.endswith(".j2"):
                # Render .j2 template (outputs right beside .j2 for private, or into homelab/ for public)
                rendered = env.get_template(rel_file.as_posix()).render(context)
                dest_file = output_dir / rel_file.with_suffix("")
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                dest_file.write_text(rendered, encoding="utf-8")
                print(f"[{mode}] Rendered: {dest_file.relative_to(output_dir)}")
            elif not is_in_place:
                # Skip private rendered files that were generated from a .j2 template
                if (src_file.parent / f"{file}.j2").exists():
                    continue
                dest_file = output_dir / rel_file
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dest_file)

if __name__ == "__main__":
    # update_dtg(REPO_ROOT)


    print("--- 1. Rendering In-Place Private Docs ---")
    # build_docs("vars_piv.yml", "private", REPO_ROOT)

    print("\n--- 2. Building Sanitized Public Repo ---")
    build_docs("vars_pub.yml.example", "public", PUBLIC_REPO_DIR)
    print("\nPublic repository sync complete.")
