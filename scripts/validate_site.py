#!/usr/bin/env python3
"""Fail-fast checks for the static Engineering Lab before Pages deployment."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
required = ["index.html", "README.md", "assets/css/lab.css", "assets/js/lab.js",
            "assets/profile-banner.svg", "assets/engineering-lab-preview.svg",
            "assets/lab-mark.svg", "data/dashboard.json"]
missing = [p for p in required if not (ROOT / p).is_file()]
if missing:
    raise SystemExit("Missing required files: " + ", ".join(missing))
html = (ROOT / "index.html").read_text(encoding="utf-8")
for asset in re.findall(r'(?:src|href)="(\\./[^"]+)"', html):
    if not (ROOT / asset.removeprefix("./")).is_file():
        raise SystemExit(f"Broken local asset reference: {asset}")
data = json.loads((ROOT / "data/dashboard.json").read_text(encoding="utf-8"))
for key in ("generated_at", "metrics", "repositories", "languages", "contribution_days", "events"):
    if key not in data:
        raise SystemExit(f"Dashboard snapshot is missing '{key}'")
for key in ("repositories", "stars", "forks", "contributions"):
    if key not in data["metrics"]:
        raise SystemExit(f"Dashboard metrics are missing '{key}'")
if not isinstance(data["repositories"], list):
    raise SystemExit("repositories must be an array")
for repo in data["repositories"]:
    if not all(k in repo for k in ("name", "html_url")):
        raise SystemExit("A repository entry is missing its name or URL")
js = (ROOT / "assets/js/lab.js").read_text(encoding="utf-8")
if "setupVisitCounter" not in js or "loadDashboard" not in js:
    raise SystemExit("Dashboard runtime is missing required initializers")
print(f"Engineering Lab validation passed: {len(data['repositories'])} repos, {len(data['contribution_days'])} contribution days.")
