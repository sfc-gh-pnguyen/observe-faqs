"""Encode and decode Observe's copied-dashboard envelope without schema conversion."""

import base64
import binascii
import json
import re


START = "/* Observe!Start "
END = " Observe!End */"


def dashboard_version(document: dict) -> str | None:
    if document.get("type") == "dashboard" and isinstance(document.get("data"), dict):
        return dashboard_version(document["data"])
    if document.get("schemaVersion") == 2 or (
        isinstance(document.get("definition"), dict)
        and isinstance(document["definition"].get("layout"), dict)
        and isinstance(document["definition"]["layout"].get("sections"), list)
    ):
        return "v2"
    if isinstance(document.get("layout"), dict) and isinstance(document["layout"].get("sections"), list):
        return "v2"
    if isinstance(document.get("stages"), list) or (
        isinstance(document.get("layout"), dict) and "stageListLayout" in document["layout"]
    ):
        return "v0"
    return None


def dashboard_name(document: dict, fallback: str = "") -> str:
    name = document.get("name") if isinstance(document, dict) else None
    if not name and document.get("type") == "dashboard" and isinstance(document.get("data"), dict):
        name = document["data"].get("name")
    value = name if isinstance(name, str) and name.strip() else fallback
    return re.sub(r"[\r\n]+", " ", value).strip()


def parse_dashboard(raw: str, preferred: str = "v2") -> tuple[dict, str]:
    document = json.loads(raw)
    if not isinstance(document, dict):
        raise ValueError("Dashboard JSON must be an object.")
    version = dashboard_version(document)
    if version is None:
        raise ValueError("Unrecognized dashboard definition; expected v2 or v0 JSON.")
    if preferred == "v0" and version != "v0":
        raise ValueError("This is a v2 dashboard. Select v2 to use it.")
    if preferred not in ("v2", "v0"):
        raise ValueError("Choose v2 or v0.")
    return document, version


def encode_dashboard(raw: str, preferred: str = "v2", fallback_name: str = "") -> tuple[str, str, str]:
    document, version = parse_dashboard(raw, preferred)
    name = dashboard_name(document, fallback_name)
    if not name:
        raise ValueError("This dashboard JSON has no name. Enter a dashboard name to use in the copied header.")
    encoded = base64.b64encode(json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).decode("ascii")
    return f"Observe Copied Dashboard\n{name}\n{START}{encoded}{END}", name, version


def decode_dashboard(text: str, preferred: str = "v2") -> tuple[str, str, str, bool]:
    if START in text:
        match = re.search(r"/\* Observe!Start\s+([A-Za-z0-9+/=\s]+?)\s+Observe!End \*/", text)
        if not match:
            raise ValueError("Malformed Observe dashboard wrapper.")
        token = "".join(match.group(1).split())
        prefix = text[:match.start()].strip().splitlines()
        header_name = prefix[-1].strip() if len(prefix) >= 2 and prefix[-2].strip() == "Observe Copied Dashboard" else ""
    else:
        token = "".join(text.split())
        header_name = ""
    try:
        raw = base64.b64decode(token, validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as error:
        raise ValueError("Invalid base64 dashboard data.") from error
    document, version = parse_dashboard(raw, preferred)
    name = dashboard_name(document, header_name)
    return json.dumps(document, indent=2, ensure_ascii=False), name, version, bool(header_name and name and header_name != name)