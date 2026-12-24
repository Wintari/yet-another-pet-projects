#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "projects.json"
INDEX_PATH = ROOT / "projects" / "README.md"
START = "<!-- BEGIN PROJECTS -->"
END = "<!-- END PROJECTS -->"
STATUSES = ("idea", "design", "prototype", "active", "paused", "archived")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIELDS = {"slug", "repo", "description", "status"}


class UserError(Exception):
    pass


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def write_text(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def is_clone_url(value: object) -> bool:
    if not isinstance(value, str) or not value or re.search(r"\s", value):
        return False
    if value.startswith("-"):
        return False
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", value):
        return True
    return re.match(r"^[^@\s]+@[^\s:]+:.+$", value) is not None


def validate_manifest(data: object) -> dict:
    if not isinstance(data, dict):
        raise UserError("projects.json must be a JSON object")
    if data.get("version") != 1:
        raise UserError("projects.json: version must be 1")
    projects = data.get("projects")
    if not isinstance(projects, list):
        raise UserError("projects.json: projects must be an array")
    seen: set[str] = set()
    for index, entry in enumerate(projects):
        at = f"projects[{index}]"
        if not isinstance(entry, dict):
            raise UserError(f"{at} must be an object")
        unknown = set(entry) - FIELDS
        if unknown:
            raise UserError(f"{at}: unknown field {sorted(unknown)[0]!r}")
        slug = entry.get("slug")
        if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
            raise UserError(f"{at}.slug must be kebab-case")
        if slug in seen:
            raise UserError(f"duplicate slug: {slug}")
        seen.add(slug)
        if not is_clone_url(entry.get("repo")):
            raise UserError(f"{at}.repo must be a full git clone URL (https://..., ssh://..., git@host:path, file://...)")
        if "status" in entry and entry["status"] not in STATUSES:
            raise UserError(f"{at}.status must be one of: {', '.join(STATUSES)}")
        if "description" in entry and not isinstance(entry["description"], str):
            raise UserError(f"{at}.description must be a string")
    return data


def load_manifest() -> dict:
    try:
        text = MANIFEST_PATH.read_text(encoding="utf-8")
    except OSError:
        raise UserError(f"cannot read {rel(MANIFEST_PATH)}")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise UserError(f"projects.json is not valid JSON: {error}")
    return validate_manifest(data)


def save_manifest(data: dict) -> None:
    write_text(MANIFEST_PATH, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def cell(value: object) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text.replace("|", "\\|")


def repo_cell(repo: str) -> str:
    if re.match(r"^https?://", repo, re.IGNORECASE):
        return f"<{repo}>"
    return f"`{repo}`"


def render_table(data: dict) -> str:
    lines = ["| Slug | Репозиторий | Статус | Описание |", "|---|---|---|---|"]
    projects = data["projects"]
    if not projects:
        lines.append("| — | Пока нет проектов | — | — |")
    for project in projects:
        description = cell(project.get("description", "")) or "—"
        lines.append(
            f"| `{project['slug']}` | {repo_cell(project['repo'])} | `{project.get('status', 'idea')}` | {description} |"
        )
    return "\n".join(lines)


def render_index_text(text: str, data: dict) -> str:
    start = text.find(START)
    end = text.find(END, start + len(START)) if start >= 0 else -1
    if start < 0 or end < 0:
        raise UserError(f"projects/README.md must contain the {START} and {END} markers")
    return text[:start] + START + "\n" + render_table(data) + "\n" + END + text[end + len(END):]


def write_rendered_index(data: dict) -> None:
    text = INDEX_PATH.read_text(encoding="utf-8")
    write_text(INDEX_PATH, render_index_text(text, data))


def git_capture(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def git_output(args: list[str]) -> str:
    result = git_capture(args)
    if result.returncode != 0:
        detail = (result.stderr or "").strip()
        raise UserError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout


def is_worktree(directory: Path) -> bool:
    result = git_capture(["-C", str(directory), "rev-parse", "--is-inside-work-tree"])
    return result.returncode == 0 and result.stdout.strip() == "true"


def project_dir(slug: str) -> Path:
    return ROOT / "projects" / slug


def target_dir(slug: str) -> Path:
    return project_dir(slug) / slug


def select_projects(data: dict, slugs: list[str]) -> list[dict]:
    if not slugs:
        return data["projects"]
    by_slug = {project["slug"]: project for project in data["projects"]}
    selected = []
    for slug in dict.fromkeys(slugs):
        project = by_slug.get(slug)
        if project is None:
            raise UserError(f"unknown project: {slug}")
        selected.append(project)
    return selected


def cmd_list(data: dict) -> int:
    print(render_table(data))
    return 0


def cmd_render() -> int:
    data = load_manifest()
    write_rendered_index(data)
    print("Updated " + rel(INDEX_PATH))
    return 0


def cmd_check() -> int:
    data = load_manifest()
    actual = INDEX_PATH.read_text(encoding="utf-8")
    expected = render_index_text(actual, data)
    if actual != expected:
        raise UserError("projects/README.md is out of date; run: python scripts/projects.py render")
    print(f"projects.json OK ({len(data['projects'])} projects); projects/README.md is in sync")
    return 0


def cmd_add(data: dict, args: argparse.Namespace) -> int:
    slug = args.slug
    repo = args.repo
    if not SLUG_RE.fullmatch(slug):
        raise UserError(f"slug must be kebab-case: {slug}")
    if not is_clone_url(repo):
        raise UserError("repo must be a full git clone URL (https://..., ssh://..., git@host:path, file://...)")
    if any(project["slug"] == slug for project in data["projects"]):
        raise UserError(f"slug already exists: {slug}")
    data["projects"].append({"slug": slug, "repo": repo, "description": args.description, "status": args.status})
    save_manifest(data)
    write_rendered_index(data)
    print(f"Added {slug} to projects.json and projects/README.md")
    print(f"Next: python scripts/projects.py sync {slug}")
    return 0


def cmd_sync(data: dict, args: argparse.Namespace) -> int:
    selected = select_projects(data, args.slugs)
    if not selected:
        print("No projects in projects.json.")
        return 0
    cloned = updated = skipped = errors = 0
    for project in selected:
        directory = target_dir(project["slug"])
        print(f"\n{project['slug']} — {project['repo']}")
        if not directory.exists():
            print(("would clone -> " if args.dry_run else "cloning -> ") + rel(directory))
            if args.dry_run:
                continue
            directory.parent.mkdir(parents=True, exist_ok=True)
            result = subprocess.run(["git", "clone", "--", project["repo"], str(directory)])
            if result.returncode != 0:
                print(f"clone failed: {project['slug']}", file=sys.stderr)
                errors += 1
            else:
                cloned += 1
            continue
        if not is_worktree(directory):
            print(f"exists but is not a git worktree: {rel(directory)}", file=sys.stderr)
            errors += 1
            continue
        dirty = git_output(["-C", str(directory), "status", "--porcelain"]).strip()
        if dirty:
            print("skipped: working tree has changes")
            skipped += 1
            continue
        upstream = git_capture(["-C", str(directory), "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"])
        if upstream.returncode != 0:
            print("skipped: no upstream branch")
            skipped += 1
            continue
        if args.dry_run:
            print("would pull --ff-only")
            continue
        result = subprocess.run(["git", "-C", str(directory), "pull", "--ff-only", "--prune"])
        if result.returncode != 0:
            print(f"pull failed: {project['slug']}", file=sys.stderr)
            errors += 1
        else:
            updated += 1
    print(f"\nSummary: cloned {cloned}, updated {updated}, skipped {skipped}, errors {errors}")
    return 1 if errors else 0


def cmd_status(data: dict, slugs: list[str]) -> int:
    selected = select_projects(data, slugs)
    if not selected:
        print("No projects in projects.json.")
        return 0
    for project in selected:
        directory = target_dir(project["slug"])
        print(f"\n{project['slug']} — {project['repo']}")
        if not directory.exists():
            print(f"  not cloned (python scripts/projects.py sync {project['slug']})")
            continue
        if not is_worktree(directory):
            print("  exists but is not a git worktree")
            continue
        out = git_output(["-C", str(directory), "status", "--short", "--branch"]).rstrip()
        for line in out.splitlines():
            print("  " + line)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="projects.py", description="Manage the hub project manifest and local git checkouts.")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("list", help="print the project table")
    sub.add_parser("check", help="validate projects.json and projects/README.md")
    sub.add_parser("render", help="regenerate projects/README.md from projects.json")
    add = sub.add_parser("add", help="add a project to the manifest")
    add.add_argument("slug")
    add.add_argument("repo")
    add.add_argument("--description", default="")
    add.add_argument("--status", choices=STATUSES, default="idea")
    sync = sub.add_parser("sync", help="clone missing projects and fast-forward existing ones")
    sync.add_argument("slugs", nargs="*")
    sync.add_argument("--dry-run", action="store_true")
    status = sub.add_parser("status", help="show git status for project checkouts")
    status.add_argument("slugs", nargs="*")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        if args.command == "render":
            return cmd_render()
        if args.command == "check":
            return cmd_check()
        data = load_manifest()
        if args.command == "list":
            return cmd_list(data)
        if args.command == "add":
            return cmd_add(data, args)
        if args.command == "sync":
            return cmd_sync(data, args)
        if args.command == "status":
            return cmd_status(data, args.slugs)
        parser.error(f"unknown command: {args.command}")
    except UserError as error:
        print(f"projects: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
