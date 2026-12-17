#!/usr/bin/env python3
"""Refresh every public repository owned by the Sea Codes GitHub account."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = "Reza-Bakhshzaei"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"
API_URL = (
    f"https://api.github.com/users/{USERNAME}/repos"
    "?type=owner&sort=updated&direction=desc&per_page=100&page="
)


def fetch_repositories() -> list[dict]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sea-codes-profile-project-updater",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    repositories: list[dict] = []
    page = 1
    while True:
        request = urllib.request.Request(f"{API_URL}{page}", headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Could not reach GitHub API: {exc}") from exc

        if not isinstance(data, list):
            raise RuntimeError("GitHub API returned an unexpected response.")
        repositories.extend(data)
        if len(data) < 100:
            break
        page += 1

    # The API endpoint returns public repositories for this account.
    # Keep forks and archived repositories too: the showcase means ALL public repos.
    return [
        repo for repo in repositories
        if repo.get("name", "").lower() != USERNAME.lower()
        and not repo.get("private", False)
    ]


def clean(value: str | None) -> str:
    text = (value or "No description provided.").strip()
    return " ".join(text.replace("|", "\\|").replace("\r", " ").replace("\n", " ").split())


def render_projects(repositories: list[dict]) -> str:
    if not repositories:
        return "_No public repositories found yet._"

    lines = [
        "| Repository | Repository |",
        "|:---|:---|",
    ]

    for index in range(0, len(repositories), 2):
        pair = repositories[index:index + 2]
        cells: list[str] = []
        for repo in pair:
            name = clean(repo.get("name", "Repository"))
            url = repo.get("html_url", f"https://github.com/{USERNAME}")
            description = clean(repo.get("description"))
            language = repo.get("language") or "Other"
            stars = repo.get("stargazers_count", 0)
            forks = repo.get("forks_count", 0)
            labels = []
            if repo.get("fork"):
                labels.append("`Fork` ")
            if repo.get("archived"):
                labels.append("`Archived` ")
            status = "".join(labels)
            cells.append(
                f"**[{name}]({url})** {status}<br>"
                f"{description}<br>"
                f"`{language}` · ⭐ {stars} · 🍴 {forks}"
            )
        if len(cells) == 1:
            cells.append(" ")
        lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(lines)


def main() -> None:
    if not README.exists():
        raise RuntimeError(f"README not found: {README}")

    content = README.read_text(encoding="utf-8")
    if content.count(START) != 1 or content.count(END) != 1:
        raise RuntimeError("README must contain exactly one pair of project markers.")

    before, remainder = content.split(START, 1)
    _, after = remainder.split(END, 1)
    projects = render_projects(fetch_repositories())
    README.write_text(f"{before}{START}\n{projects}\n{END}{after}", encoding="utf-8")
    print("Updated all public repositories in README.md")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
