#####################################################################################
# SECTION 1 - METADATA & IMPORTS
#####################################################################################
"""
Governance, Risk, & Policy Variable Exporter & Validator
Purpose: Extract named Excel Tables (tbl_vlan, tbl_host, tbl_guest, tbl_service)
from var_secrets.xlsx, validate relational integrity per environment (piv/pub),
deep-merge with var_global.yml, and generate vars_piv.yml & vars_pub.yml.example.
"""

import ipaddress
from copy import deepcopy
from pathlib import Path
from typing import Any

import openpyxl
import yaml

#####################################################################################
# SECTION 2 - GLOBAL VARIABLES
#####################################################################################

SCRIPT_DIR = Path(__file__).resolve().parent
WORKBOOK_PATH = SCRIPT_DIR / "var_secrets.xlsx"
GLOBAL_VARS_PATH = SCRIPT_DIR / "var_global_secrets.yml"
IS_SEGMENTED = False

OUTPUT_TARGETS = {
    "piv": SCRIPT_DIR / "vars_piv_secrets.yml",
    "pub": SCRIPT_DIR / "vars_pub_secrets.yml",
}

TABLE_CONFIG = {
    "vlan": {"table": "tbl_vlan", "pk": "id"},
    "host": {"table": "tbl_host", "pk": "hostname"},
    "guest": {"table": "tbl_guest", "pk": "hostname"},
    "service": {"table": "tbl_service", "pk": "service"},
}

TABLE_CONFIG_FLAT = {
    "vlan": {"table": "tbl_vlan_flat", "pk": "id"},
    "host": {"table": "tbl_host_flat", "pk": "hostname"},
    "guest": {"table": "tbl_guest_flat", "pk": "hostname"},
    "service": {"table": "tbl_service_flat", "pk": "service"},
}

SECTION_HEADERS = {
    "baselines": (
        "\n# ==============================================================================\n"
        "# BASELINES & GLOBAL DEFAULTS\n"
        "# ==============================================================================\n"
    ),
    "network": (
        "\n# ==============================================================================\n"
        "# NETWORK & VLANS\n"
        "# ==============================================================================\n"
    ),
    "node": (
        "\n# ==============================================================================\n"
        "# PHYSICAL NODES\n"
        "# ==============================================================================\n"
    ),
    "guest": (
        "\n# ==============================================================================\n"
        "# VIRTUAL GUESTS (VMs & LXCs)\n"
        "# ==============================================================================\n"
    ),
    "services": (
        "\n# ==============================================================================\n"
        "# SERVICES\n"
        "# ==============================================================================\n"
    ),
}

#####################################################################################
# SECTION 3 - HELPER FUNCTIONS
#####################################################################################


def read_excel_table(wb: openpyxl.Workbook, sheet_name: str, table_name: str) -> list[dict[str, Any]]:
    """Read an official Excel Named Table into a list of clean row dictionaries."""
    if sheet_name not in wb.sheetnames:
        raise ValueError(f"[Excel] Missing required sheet: '{sheet_name}'")

    ws = wb[sheet_name]
    if table_name not in ws.tables:
        raise ValueError(f"[Excel] Missing named table '{table_name}' on sheet '{sheet_name}'")

    ref = ws.tables[table_name].ref
    rows = list(ws[ref])
    if len(rows) < 2:
        return []

    # Normalize headers (strip whitespace, lowercase, remove '(pk)'/'(fk)' suffixes)
    headers = []
    for cell in rows[0]:
        raw = str(cell.value or "").strip().lower()
        clean = raw.strip()
        headers.append(clean)

    records: list[dict[str, Any]] = []
    for row_idx, row in enumerate(rows[1:], start=2):
        values = [cell.value for cell in row]
        if all(v is None or str(v).strip() == "" for v in values):
            continue  # Skip empty template rows at bottom of table

        record = {"_row": row_idx}
        for header, val in zip(headers, values):
            if not header:
                continue
            record[header] = val.strip() if isinstance(val, str) else val
        records.append(record)

    return records


def normalize_ports(raw_ports: Any) -> dict[str, list[int]]:
    """Convert comma-separated port cells into a clean YAML dict."""
    if raw_ports is None or str(raw_ports).strip() == "":
        return {}
    #parts = [p.strip() for p in str(raw_ports).split(",") if p.strip()]
    #return [int(p) if p.isdigit() else p for p in parts]
    ports = {}
    for pair in raw_ports.split(","):
        if ":" in pair:
            k, v = pair.split(":", 1)
            ports[k.strip()] = int(v.strip())
    return ports

def normalize_parents(raw_parents: Any) -> list[str]:
    """Convert comma-separate parent cell into a clean YAML list"""
    if raw_parents is None or str(raw_parents).strip() == "":
        return []
    return [item.strip().lower() for item in raw_parents.split(",") if item.strip()]

def parse_and_validate_slice(raw_tables: dict[str, list[dict[str, Any]]], env_type: str, tc: dict[str, dict[str, str]]) -> dict[str, dict[Any, dict[str, Any]]]:
    """Filter rows by env_type ('piv'/'pub'), enforce schema rules, and check FKs."""
    errors: list[str] = []
    parsed: dict[str, dict[Any, dict[str, Any]]] = {"vlans": {}, "node": {}, "guest": {}, "services": {}}

    # 1. Filter and key each table by primary key
    table_map = {"vlan": "vlans", "host": "node", "guest": "guest", "service": "services"}
    for key, out_key in table_map.items():
        pk_field = tc[key]["pk"]
        print(f"key: {key}, pk: {pk_field}")
        slice_rows = [r for r in raw_tables[key] if str(r.get("type", "")).strip().lower() == env_type]
        #print(slice_rows)

        for row in slice_rows:
            # print(row)
            # continue
            row_num = row.pop("_row")           # Clean data: rm row index marker
            row.pop("type", None)               # Clean data: rm type piv / pub
            pk_val = row.get(pk_field)          # Get data: find pk field

            if pk_val is None or str(pk_val).strip() == "":
                errors.append(f"[{env_type}][{key} row {row_num}] Missing primary key '{pk_field}'")
                continue

            if key in ("vlan", "guest") and pk_field == "id":
                pk_val = int(pk_val)
            if "vlan_id" in row and row["vlan_id"] is not None:
                row["vlan_id"] = int(row["vlan_id"])
            if "vmid" in row and row["vmid"] is not None:
                row["vmid"] = int(row["vmid"])
            if key == "service" or key == "guest":
                if key == "service":
                    row["ports"] = normalize_ports(row.get("ports"))
                row["parent"] = normalize_parents(row.get("parent"))

            if pk_val in parsed[out_key]:
                errors.append(f"[{env_type}][{key} row {row_num}] Duplicate primary key '{pk_val}'")
                continue

            # Validate IPv4 format if present
            ip_val = row.get("ip")
            if ip_val:
                try:
                    ipaddress.IPv4Address(str(ip_val))
                except ValueError:
                    errors.append(f"[{env_type}][{key} '{pk_val}'] Invalid IPv4 address: '{ip_val}'")

            row.pop(pk_field, None)
            print(row)
            # continue
            parsed[out_key][pk_val.lower() if isinstance(pk_val, str) else pk_val] = row

    # 2. Referential integrity (Foreign Key) checks within the same slice
    valid_vlans = set(parsed["vlans"].keys())
    valid_hosts = set(parsed["node"].keys())
    valid_guests = set(parsed["guest"].keys())

    print(f"vlans: {valid_vlans}\nhosts: {valid_hosts}\nguests: {valid_guests}\nservices: {set(parsed["services"].keys())}")

    for hostname, h in parsed["node"].items():
        if h.get("vlan_id") not in valid_vlans:
            errors.append(f"[{env_type}][host '{hostname}'] Unknown vlan_id: '{h.get('vlan_id')}'")

    for hostname, g in parsed["guest"].items():
        if g.get("vlan_id") not in valid_vlans:
            errors.append(f"[{env_type}][guest '{hostname}'] Unknown vlan_id: '{g.get('vlan_id')}'")
        for p in g.get("parent"):
            if p not in valid_hosts:
                errors.append(f"[{env_type}][guest '{hostname}'] Unknown parent host: '{p}'")

    for svc_name, s in parsed["services"].items():
        targets = s.get("parent") or []
        t_type = str(s.get("target_type", "")).strip().lower()
        if t_type not in ("host", "guest"):
            errors.append(f"[{env_type}][service '{svc_name}'] Invalid t_type '{t_type}' (expected 'host' or 'guest')")
            continue
        valid_pool = valid_hosts if t_type == "host" else valid_guests
        for t in targets:
            t = t.lower()
            if t not in valid_pool:
                errors.append(f"[{env_type}][service '{svc_name}'] Target {t_type} not found: '{t}'")
            

    if errors:
        error_report = "\n  - ".join(errors)
        raise ValueError(f"Data validation failed for '{env_type}':\n  - {error_report}")

    data = {}
    for k,v in parsed.items():
        if k == "vlans":
            data["network"] = {k: v}
        else:
            data[k] = v
    return data


def deep_merge(base: dict[str, Any], override: dict[str, Any], mode: str) -> dict[str, Any]:
    """Recursively merge override dictionary into base dictionary."""
    result = deepcopy(base)
    result = resolve_env(result, mode)
    for k, v in override.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = deep_merge(result[k], v, mode)
        else:
            result[k] = deepcopy(v)
    return result

def resolve_env(data: Any, mode: str) -> Any:
    """Collapse any dict containing 'piv'/'pub' keys down to the selected mode"""
    if isinstance(data, dict):
        if "piv" in data and "pub" in data:
            return deepcopy(data[mode])
        return {k: resolve_env(v,mode) for k, v in data.items()}
    return deepcopy(data)

def to_yaml_lines(data, indent: int = 0) -> list[str]:
    """Recursively serialize a dictionary or list into indented YAML lines."""
    pad = "  " * indent  # 2 spaces per level (never \t in YAML!)
    lines = []

    if isinstance(data, dict):
        for k, v in data.items():
            # Quote key only if it has spaces (like "Ubuntu Server")
            if indent == 1 and isinstance(v, dict):
                lines.append("")
            key_str = f'"{k}"' if isinstance(k, str) and " " in k else str(k)

            if isinstance(v, dict):
                lines.append(f"{pad}{key_str}:")
                lines.extend(to_yaml_lines(v, indent + 1))
            elif isinstance(v, list):
                # Inline short lists like ["srv-net", "vm-net"] or multi-line
                lines.append(f"{pad}{key_str}:")
                lines.extend(to_yaml_lines(v, indent + 1))
            else:
                lines.append(f"{pad}{key_str}: {_format_scalar(v)}")

    elif isinstance(data, list):
        for item in data:
            lines.append(f"{pad}- {_format_scalar(item)}")

    return lines

def _format_scalar(val) -> str:
    """Convert a Python scalar into its properly quoted YAML string representation."""
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    # Escape any internal double quotes just in case
    escaped = str(val).replace('"', '\\"')
    return f'"{escaped}"'


#####################################################################################
# SECTION 4 - ORCHESTRATION
#####################################################################################


def export_vars() -> None:
    """Load Excel tables + var_global.yml, validate slices, and write YAML outputs."""
    if not WORKBOOK_PATH.exists():
        raise FileNotFoundError(f"[Exporter] Workbook not found: {WORKBOOK_PATH}")

    global_vars = {}
    if GLOBAL_VARS_PATH.exists():
        global_vars = yaml.safe_load(GLOBAL_VARS_PATH.read_text(encoding="utf-8")) or {}

    wb = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True)

    tc = TABLE_CONFIG if IS_SEGMENTED else TABLE_CONFIG_FLAT
    
    raw_tables = {
        key: read_excel_table(wb, key, cfg["table"])
        for key, cfg in tc.items()
    }
    wb.close()
    #print(raw_tables)

    for env_type, out_path in OUTPUT_TARGETS.items():
        print("env: ", env_type)
        env_data = parse_and_validate_slice(raw_tables, env_type, tc)
        merged = deep_merge(global_vars, env_data, env_type)

        lines = [
            f"# AUTO-GENERATED BY GRC_Export_Vars.py ({env_type.upper()})",
            f"# Source: {WORKBOOK_PATH.name} + {GLOBAL_VARS_PATH.name}",
            f"# Do not edit manually — changes will be overwritten on next build."
            "\n",
        ]
        #yaml_body = yaml.safe_dump(merged, sort_keys=False, default_flow_style=False)
        for k,v in merged.items():
            if k in SECTION_HEADERS:
                lines.append(SECTION_HEADERS[k])
            lines.extend(to_yaml_lines({k: v}))
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        #out_path.write_text(header + yaml_body, encoding="utf-8")
        print(f"[Vars] Exported {env_type.upper()} -> {out_path.name}")


if __name__ == "__main__":
    export_vars()
