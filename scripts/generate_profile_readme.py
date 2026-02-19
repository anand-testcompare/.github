#!/usr/bin/env python3
"""Generate a topic-grouped profile README from GitHub repository metadata."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, UTC
from pathlib import Path


DEFAULT_EXTRA_OWNERS = ("OpenOntologyProject", "silkietools")
SECTION_ORDER = (
    "account",
    "palantir",
    "ai_agents",
    "pharma",
    "tooling",
    "misc",
)
SECTION_TITLES = {
    "account": "Account Infrastructure",
    "palantir": "Palantir & Foundry",
    "ai_agents": "AI & Agent Systems",
    "pharma": "Pharma & Medtech",
    "tooling": "Developer Tooling & Infrastructure",
    "misc": "Miscellaneous",
}

PALANTIR_TOPICS = {"palantir", "palantir-foundry", "compute-modules", "foundry", "osdk"}
PALANTIR_KEYWORDS = ("palantir", "foundry", "compute module", "compute-modules", "osdk")

AI_TOPICS = {
    "ai",
    "agent",
    "agents",
    "agentic",
    "dspy",
    "llm",
    "mcp",
    "opencode",
    "diagram-editor",
    "diagramming",
}
AI_KEYWORDS = ("agentic", "agent", "llm", "opencode", "diagram")

PHARMA_TOPICS = {"pharma", "medtech", "rx", "qms", "lims", "ontology", "drug-safety"}
PHARMA_KEYWORDS = ("pharma", "medtech", "clinical", "ontology", "drug safety")

TOOLING_TOPICS = {"dotfiles", "nixos", "devops", "omarchy", "osx", "infra", "infrastructure"}
TOOLING_KEYWORDS = ("dotfiles", "nixos", "tooling", "template", "scaffold", "config")

EXTERNAL_RELEVANCE = {
    "palantir": 6,
    "palantir-foundry": 6,
    "compute-modules": 5,
    "foundry": 5,
    "typescript": 4,
    "agentic": 2,
    "ontology": 2,
    "databricks": 1,
}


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
            "name,nameWithOwner,isPrivate,description,repositoryTopics,url,updatedAt",
        ]
    )
    repos = json.loads(out)
    for repo in repos:
        owner_login = ""
        if repo.get("nameWithOwner"):
            owner_login = repo["nameWithOwner"].split("/", 1)[0]
        repo["ownerLogin"] = owner_login
    return repos


def topic_names(repo: dict) -> set[str]:
    topics = set()
    for topic in repo.get("repositoryTopics") or []:
        name = (topic.get("name") or "").strip().lower()
        if name:
            topics.add(name)
    return topics


def searchable_text(repo: dict) -> str:
    topics = " ".join(sorted(topic_names(repo)))
    return " ".join(
        [
            (repo.get("name") or "").lower(),
            (repo.get("description") or "").lower(),
            topics,
        ]
    )


def has_signal(topics: set[str], text: str, topic_signals: set[str], keyword_signals: tuple[str, ...]) -> bool:
    if topic_signals & topics:
        return True
    return any(signal in text for signal in keyword_signals)


def classify(repo: dict, primary_owner: str) -> str:
    name = (repo.get("name") or "").lower()
    owner = (repo.get("ownerLogin") or "").lower()
    topics = topic_names(repo)
    text = searchable_text(repo)

    if owner == primary_owner.lower() and name in {".github", primary_owner.lower()}:
        return "account"

    if has_signal(topics, text, PALANTIR_TOPICS, PALANTIR_KEYWORDS):
        return "palantir"
    if has_signal(topics, text, PHARMA_TOPICS, PHARMA_KEYWORDS):
        return "pharma"
    if has_signal(topics, text, TOOLING_TOPICS, TOOLING_KEYWORDS):
        return "tooling"
    if has_signal(topics, text, AI_TOPICS, AI_KEYWORDS):
        return "ai_agents"
    return "misc"


def external_relevance_score(repo: dict) -> int:
    name = (repo.get("name") or "").lower()
    if name == ".github":
        return -999

    topics = topic_names(repo)
    text = searchable_text(repo)
    score = 0

    for signal, weight in EXTERNAL_RELEVANCE.items():
        if signal in topics:
            score += weight
        elif signal in text:
            score += max(1, weight // 2)

    if "template" in name or "template" in text:
        score -= 5
    return score


def select_external_repos(repos: list[dict], max_per_owner: int) -> list[dict]:
    ranked: list[tuple[int, dict]] = []
    for repo in repos:
        if repo.get("isPrivate"):
            continue
        score = external_relevance_score(repo)
        if score >= 3:
            ranked.append((score, repo))

    ranked.sort(key=lambda item: (item[0], item[1].get("updatedAt") or ""), reverse=True)
    return [repo for _, repo in ranked[:max_per_owner]]


def line_label(repo: dict, primary_owner: str) -> str:
    owner = repo.get("ownerLogin") or ""
    if owner.lower() == primary_owner.lower():
        return repo["name"]
    return repo.get("nameWithOwner") or repo["name"]


def to_line(repo: dict, primary_owner: str) -> str:
    desc = (repo.get("description") or "").strip() or "No description yet."
    visibility = "private" if repo.get("isPrivate") else "public"
    return f"- [`{line_label(repo, primary_owner)}`]({repo['url']}) `[{visibility}]` - {desc}"


def dedupe_extra_owners(primary_owner: str, extra_owners: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []
    for owner in extra_owners:
        clean = owner.strip()
        if not clean:
            continue
        if clean.lower() == primary_owner.lower():
            continue
        if clean.lower() in seen:
            continue
        seen.add(clean.lower())
        deduped.append(clean)
    return deduped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", default="anand-testcompare")
    parser.add_argument(
        "--extra-owner",
        action="append",
        default=None,
        help="Additional owner/org to sample selected public repositories from. Repeatable.",
    )
    parser.add_argument(
        "--max-extra-per-owner",
        type=int,
        default=1,
        help="Maximum selected public repos to include per extra owner/org.",
    )
    parser.add_argument("--output", required=True)
    parser.add_argument("--include-private", action="store_true", default=False)
    args = parser.parse_args()

    extra_owners = args.extra_owner if args.extra_owner is not None else list(DEFAULT_EXTRA_OWNERS)
    extra_owners = dedupe_extra_owners(args.owner, extra_owners)

    repos = list_repos(args.owner)
    if args.include_private:
        visible_repos = repos
    else:
        visible_repos = [repo for repo in repos if not repo["isPrivate"]]

    external_selected: list[dict] = []
    for owner in extra_owners:
        candidates = list_repos(owner)
        external_selected.extend(select_external_repos(candidates, args.max_extra_per_owner))

    repos = visible_repos + external_selected

    sections = {key: [] for key in SECTION_ORDER}

    for repo in repos:
        sections[classify(repo, args.owner)].append(repo)

    for key in sections:
        sections[key].sort(
            key=lambda repo: (
                (repo.get("ownerLogin") or "").lower(),
                (repo.get("name") or "").lower(),
            )
        )

    lines: list[str] = []
    lines.append("# Anand Pant")
    lines.append("")
    lines.append("Builder focused on agentic systems, data products, and practical automation.")
    lines.append("")
    lines.append(
        f"Last refreshed: `{datetime.now(UTC).date()}` from live GitHub metadata. "
        f"Total repositories shown: **{len(repos)}**."
    )
    lines.append("")
    if extra_owners:
        lines.append(
            f"Including selected public repositories from: **{', '.join(extra_owners)}**."
        )
        lines.append("")
    lines.append("## Repository Index")
    lines.append("")

    for section in SECTION_ORDER:
        repos_in_section = sections[section]
        if not repos_in_section:
            continue
        lines.append(f"### {SECTION_TITLES[section]} ({len(repos_in_section)})")
        lines.extend(to_line(repo, args.owner) for repo in repos_in_section)
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    if args.include_private:
        lines.append("- Private repositories from the primary owner are listed intentionally.")
    else:
        lines.append("- Private repositories from the primary owner are intentionally omitted.")
    lines.append("- External organization picks are public-only and selected by topic/metadata relevance.")
    lines.append("- Re-run this script when repositories are created, renamed, or archived.")

    Path(args.output).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
