#!/usr/bin/env python3
"""Generate a grouped profile README from GitHub repository metadata."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, UTC
from pathlib import Path


def run(args: list[str]) -> str:
    proc = subprocess.run(args, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "command failed")
    return proc.stdout


def list_repos(owner: str, limit: int = 300) -> list[dict]:
    out = run(
        [
            "gh",
            "repo",
            "list",
            owner,
            "--limit",
            str(limit),
            "--json",
            "name,isPrivate,description,repositoryTopics,url,updatedAt",
        ]
    )
    return json.loads(out)


def classify(repo: dict) -> str:
    name = repo["name"]
    if name in {".github", "anand-testcompare"}:
        return "account"
    if not repo["isPrivate"]:
        return "public"

    text = " ".join(
        [
            name.lower(),
            (repo.get("description") or "").lower(),
            " ".join((topic.get("name") or "").lower() for topic in (repo.get("repositoryTopics") or [])),
        ]
    )

    retail = [
        "retail",
        "arbitrage",
        "scraper",
        "marketplace",
        "sourcing",
        "homedepot",
        "ebay",
        "packout",
        "sku",
        "silkie-tools",
        "fetch-n-sketch",
        "fetch-to-sketch",
        "eye-inthesky",
    ]
    pharma = [
        "pharma",
        "medtech",
        "rx",
        "ontology",
        "batch-iq",
        "dispo",
        "smedwise",
        "qms",
        "lims",
        "nexus",
        "lab-tests",
        "overdoseanalytics",
        "inquirydb",
        "evidencedesk",
    ]
    three_d = [
        "voxel",
        "threejs",
        "geomweaver",
        "cadquery",
        "svg",
        "excalidraw",
        "sketch",
        "mesh",
        "design_to_deploy",
        "3d",
    ]

    if any(k in text for k in retail):
        return "private_retail"
    if any(k in text for k in pharma):
        return "private_pharma"
    if any(k in text for k in three_d):
        return "private_3d"
    return "private_ai_platform"


def to_line(repo: dict) -> str:
    desc = (repo.get("description") or "").strip() or "No description yet."
    return f"- [`{repo['name']}`]({repo['url']}) - {desc}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="anand-testcompare")
    parser.add_argument("--output", required=True)
    parser.add_argument("--include-private", action="store_true", default=False)
    args = parser.parse_args()

    repos = list_repos(args.owner)
    if not args.include_private:
        repos = [repo for repo in repos if not repo["isPrivate"]]

    sections = {
        "account": [],
        "public": [],
        "private_retail": [],
        "private_pharma": [],
        "private_3d": [],
        "private_ai_platform": [],
    }

    for repo in repos:
        sections[classify(repo)].append(repo)
    for key in sections:
        sections[key].sort(key=lambda repo: repo["name"].lower())

    lines: list[str] = []
    lines.append("# Anand Pant")
    lines.append("")
    lines.append("Builder focused on agentic systems, data products, and practical automation.")
    lines.append("")
    lines.append(
        f"Last refreshed: `{datetime.now(UTC).date()}` from live GitHub metadata. "
        f"Total repositories: **{len(repos)}**."
    )
    lines.append("")
    lines.append("## Repository Index")
    lines.append("")

    lines.append(f"### Account Infrastructure ({len(sections['account'])})")
    lines.extend(to_line(repo) for repo in sections["account"])
    lines.append("")

    lines.append(f"### Public Repositories ({len(sections['public'])})")
    lines.extend(to_line(repo) for repo in sections["public"])
    lines.append("")

    if args.include_private:
        lines.append(f"### Private: Retail, Commerce, and Scraping ({len(sections['private_retail'])})")
        lines.extend(to_line(repo) for repo in sections["private_retail"])
        lines.append("")

        lines.append(f"### Private: Pharma, Medtech, and Quality ({len(sections['private_pharma'])})")
        lines.extend(to_line(repo) for repo in sections["private_pharma"])
        lines.append("")

        lines.append(f"### Private: 3D, CAD, and Design ({len(sections['private_3d'])})")
        lines.extend(to_line(repo) for repo in sections["private_3d"])
        lines.append("")

        lines.append(
            f"### Private: AI, Agents, Platform, and Experiments ({len(sections['private_ai_platform'])})"
        )
        lines.extend(to_line(repo) for repo in sections["private_ai_platform"])
        lines.append("")

        lines.append("## Notes")
        lines.append("")
        lines.append("- Private repositories are listed intentionally and their names are public in profile view.")
        lines.append("- Re-run this script when repositories are created, renamed, or archived.")
    else:
        lines.append("## Notes")
        lines.append("")
        lines.append("- Private repositories are intentionally omitted from this profile view.")
        lines.append("- Re-run this script when repositories are created, renamed, or archived.")

    Path(args.output).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
