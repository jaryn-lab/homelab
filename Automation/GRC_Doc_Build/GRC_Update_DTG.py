import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_REPO_ROOT = SCRIPT_DIR.parent.parent  # Points to homelab-private root


def resolve_target_file(file_path: Path) -> Path | None:
    """Ensure we edit the .j2 source template if one exists, otherwise standalone .md."""
    if not file_path.is_file():
        return None
    if file_path.name.endswith(".md.j2"):
        return file_path
    if file_path.suffix == ".md":
        j2_sibling = file_path.parent / f"{file_path.name}.j2"
        return j2_sibling if j2_sibling.exists() else file_path
    return None


def get_git_modified_files(repo_root: Path) -> list[Path]:
    """Return unique modified/untracked source docs via git status."""
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

    seen = set()
    targets = []
    for line in res.stdout.splitlines():
        if len(line) < 4 or "D" in line[:2]:
            continue

        rel_path_str = line[3:].strip().strip('"')
        if " -> " in rel_path_str:
            rel_path_str = rel_path_str.split(" -> ")[-1]

        resolved = resolve_target_file(repo_root / rel_path_str)
        if resolved and resolved not in seen:
            seen.add(resolved)
            targets.append(resolved)

    return targets


def append_audit_log_row(body: str, date_str: str, version: str, summary: str, backup_verified: str) -> str:
    """Append a markdown table row to Section 7 (Change & Audit Log) if present."""
    section_match = re.search(
        r"(^##\s+7\.\s+Change\s+&\s+Audit\s+Log.*?)(?=^##\s+|\Z)",
        body,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not section_match:
        return body

    section_text = section_match.group(1)
    lines = section_text.splitlines()

    last_table_idx = None
    for idx, line in enumerate(lines):
        if line.strip().startswith("|"):
            last_table_idx = idx

    if last_table_idx is None:
        return body

    new_row = f"| {date_str} | {version} | {summary} | {backup_verified} |"
    lines.insert(last_table_idx + 1, new_row)
    updated_section = "\n".join(lines) + ("\n" if section_text.endswith("\n") else "")

    return body[:section_match.start(1)] + updated_section + body[section_match.end(1):]


def process_file(file_path: Path, repo_root: Path, force_prompt: bool = False):
    """Update last_reviewed DTG and optionally prompt for version + Section 7 audit entry."""
    today_str = datetime.now().strftime("%Y-%m-%d")
    fm_pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

    content = file_path.read_text(encoding="utf-8")
    match = fm_pattern.match(content)
    if not match:
        return

    fm_raw = match.group(1)
    body = content[match.end():]

    try:
        fm_data = yaml.safe_load(fm_raw) or {}
    except yaml.YAMLError:
        return

    if "last_reviewed" not in fm_data:
        return

    current_reviewed = str(fm_data.get("last_reviewed", "")).strip()
    if current_reviewed == today_str and not force_prompt:
        return

    try:
        rel_name = file_path.relative_to(repo_root)
    except ValueError:
        rel_name = file_path.name

    current_ver = str(fm_data.get("version", "1.0.0")).strip()

    print(f"\n[DTG Update] {rel_name} (last_reviewed: {current_reviewed} -> {today_str})")
    summary = input("  Change / Audit Summary (Enter to skip audit row): ").strip()

    new_ver = current_ver
    if summary:
        ver_input = input(f"  New Version [current: {current_ver}] (Enter to keep): ").strip()
        if ver_input:
            new_ver = ver_input
        backup_input = input("  Backup Verified? (Yes/No) [default: No]: ").strip() or "No"
        body = append_audit_log_row(body, today_str, new_ver, summary, backup_input)

    updated_fm = re.sub(
        r"^(last_reviewed:\s*).*$",
        rf"\g<1>{today_str}",
        fm_raw,
        flags=re.MULTILINE,
    )
    if new_ver != current_ver:
        updated_fm = re.sub(
            r"^(version:\s*).*$",
            rf"\g<1>{new_ver}",
            updated_fm,
            flags=re.MULTILINE,
        )

    file_path.write_text(f"---\n{updated_fm}\n---\n{body}", encoding="utf-8")
    print(f"  -> Saved DTG update to {rel_name}")


def update_dtg(repo_root: Path = DEFAULT_REPO_ROOT, target_file: str | Path | None = None):
    """Entry point for both standalone CLI execution and imports."""
    if target_file:
        resolved = resolve_target_file(Path(target_file).resolve())
        if resolved:
            process_file(resolved, repo_root, force_prompt=True)
        else:
            print(f"[DTG Update] Skipped (not a valid .md/.md.j2 doc): {target_file}")
        return

    modified_files = get_git_modified_files(repo_root)
    if not modified_files:
        return

    print("--- 0. Checking Modified Docs for DTG & Audit Updates ---")
    for file_path in modified_files:
        process_file(file_path, repo_root, force_prompt=False)


if __name__ == "__main__":
    cli_target = sys.argv[1] if len(sys.argv) > 1 else None
    update_dtg(DEFAULT_REPO_ROOT, target_file=cli_target)
