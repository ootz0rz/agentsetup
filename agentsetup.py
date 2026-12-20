# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "rich>=13.7",
#     "questionary>=2.0",
#     "tomli-w>=1.0",
# ]
# ///
"""agentsetup: a wizard that prepares GitHub and a Docker sandbox for an AI-agent project.

    uv run agentsetup.py             menu
    uv run agentsetup.py board       one-time: create the project board
    uv run agentsetup.py project     per project: GitHub, sandbox, guided manual steps
    uv run agentsetup.py rotate      replace a project's tokens
    uv run agentsetup.py status      check tools and list projects

Add --dry-run to any command to see every change without making it.

The wizard never reads or stores a token. Tokens are pasted straight into the
prompts of `sbx` and `gh`, which keep them in their own secret stores.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import shlex
import shutil
import subprocess
import sys
import tomllib
import webbrowser
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlencode

import questionary
import tomli_w
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

# =============================================================================
# CONFIG: the board schema and defaults. Edit here, then re-run `board`.
# Re-running is safe: existing options keep their identity and nothing that
# already exists on the board is removed.
# =============================================================================

BOARD_TITLE = "Engineering HQ"

# The Status column.
#   label  the label an agent puts on an issue to move its card. None means the
#          status can only be set on the board, which only you can reach.
#   color  shows whose move it is:
#          GRAY parked, BLUE/YELLOW agent working, GREEN queued for an agent,
#          RED/ORANGE waiting on you, PURPLE finished.
STATUSES = [
    {"name": "Backlog", "color": "GRAY", "label": "status:backlog",
     "description": "Captured, not yet shaped or prioritised."},
    {"name": "Discovery", "color": "BLUE", "label": "status:discovery",
     "description": "Agent is investigating feasibility or scope."},
    {"name": "Planning", "color": "BLUE", "label": "status:planning",
     "description": "Agent is writing the plan and acceptance criteria."},
    {"name": "Ready", "color": "GREEN", "label": None,
     "description": "Approved by you. Available for an agent to start."},
    {"name": "In Progress", "color": "YELLOW", "label": "status:in-progress",
     "description": "Agent is implementing."},
    {"name": "Blocked", "color": "RED", "label": "status:blocked",
     "description": "Cannot continue. See the latest comment."},
    {"name": "Needs Human Decision", "color": "RED", "label": "status:needs-human",
     "description": "Waiting on a decision from you."},
    {"name": "PR Review", "color": "ORANGE", "label": "status:pr-review",
     "description": "Pull request open and waiting for your review."},
    {"name": "QA / Verification", "color": "YELLOW", "label": "status:qa",
     "description": "Agent is verifying the change."},
    {"name": "Done", "color": "PURPLE", "label": None,
     "description": "Closed as completed. Set automatically."},
    {"name": "Cancelled", "color": "GRAY", "label": None,
     "description": "Will not be done. Set by you."},
]

# A new GitHub project starts with Todo / In Progress / Done. Reuse "Todo".
RENAME_DEFAULT_OPTIONS = {"Todo": "Backlog"}

STATUS_ON_OPEN = "Backlog"        # new issue with no status label
STATUS_ON_REOPEN = "Backlog"      # reopened issue with no status label
STATUS_ON_COMPLETED = "Done"      # issue closed as completed

# Custom fields. Repository, Milestone, Linked pull requests and dependencies
# already exist in GitHub, so they are not listed here.
#   from_labels  mirrors an issue label into the field (label -> option name).
FIELDS = [
    {"name": "Priority", "type": "SINGLE_SELECT", "options": [
        ("P0 Critical", "RED", "Drop everything."),
        ("P1 High", "ORANGE", "Next up."),
        ("P2 Normal", "YELLOW", "Planned work."),
        ("P3 Low", "GRAY", "Nice to have."),
    ]},
    {"name": "Task type", "type": "SINGLE_SELECT", "options": [
        ("Feature", "GREEN", "New capability."),
        ("Bug", "RED", "Something is broken."),
        ("Technical debt", "ORANGE", "Cleanup or refactoring."),
        ("Documentation", "BLUE", "Docs only."),
    ], "from_labels": {
        "feature": "Feature",
        "bug": "Bug",
        "technical-debt": "Technical debt",
        "documentation": "Documentation",
    }},
    {"name": "Agent role", "type": "SINGLE_SELECT", "options": [
        ("Engineering Lead", "PURPLE", "Decomposition, dependencies, coordination."),
        ("Product Manager", "PURPLE", "Requirements and acceptance criteria."),
        ("Architect", "PURPLE", "Design proposals and ADRs."),
        ("Frontend Engineer", "BLUE", "UI, accessibility, client side."),
        ("Backend Engineer", "BLUE", "APIs, business logic, data."),
        ("Full-Stack Engineer", "BLUE", "End-to-end features."),
        ("DevOps Engineer", "GRAY", "Infrastructure, CI/CD, environments."),
        ("QA Engineer", "YELLOW", "Tests and verification."),
        ("Code Reviewer", "YELLOW", "Correctness and maintainability review."),
        ("Security Reviewer", "RED", "Security and dependency review."),
        ("Researcher", "GREEN", "Investigation and feasibility."),
        ("Maintenance Engineer", "GRAY", "Bug fixes, updates, technical debt."),
    ]},
    {"name": "Agent session", "type": "TEXT"},
    {"name": "Complexity", "type": "SINGLE_SELECT", "options": [
        ("XS", "GRAY", "Minutes."),
        ("S", "GREEN", "Under an hour."),
        ("M", "YELLOW", "A few hours."),
        ("L", "ORANGE", "A day or more."),
        ("XL", "RED", "Should probably be split."),
    ]},
    {"name": "Risk", "type": "SINGLE_SELECT", "options": [
        ("Low", "GREEN", "Contained and easy to undo."),
        ("Medium", "YELLOW", "Touches shared code or data."),
        ("High", "RED", "Security, data loss or architecture."),
    ]},
    {"name": "Target date", "type": "DATE"},
    {"name": "Approval", "type": "SINGLE_SELECT", "options": [
        ("Merge only", "GRAY", "You review the pull request."),
        ("Plan and merge", "YELLOW", "You approve the plan before work starts."),
        ("Architecture decision", "RED", "Needs a decision from you first."),
    ]},
]

# Repo labels that are not statuses: (name, colour, description).
LABELS = [
    ("feature", "1A7F37", "New capability."),
    ("bug", "CF222E", "Something is broken."),
    ("technical-debt", "BC4C00", "Cleanup or refactoring."),
    ("documentation", "0969DA", "Docs only."),
    ("frontend", "8250DF", "Area: UI and client side."),
    ("backend", "8250DF", "Area: APIs, logic, data."),
    ("devops", "8250DF", "Area: infrastructure and CI."),
    ("security", "8250DF", "Area: security."),
    ("research", "8250DF", "Area: investigation."),
    ("needs-architecture", "B60205", "Touches architecture. Needs a decision before work continues."),
]

LABEL_COLOR = {
    "GRAY": "8B949E", "BLUE": "0969DA", "GREEN": "1A7F37", "YELLOW": "BF8700",
    "ORANGE": "BC4C00", "RED": "CF222E", "PINK": "BF3989", "PURPLE": "8250DF",
}

# Board views. `fields` are extra columns or card fields to show.
VIEWS = [
    {"name": "Needs me", "layout": "board",
     "filter": 'status:"Blocked","Needs Human Decision","PR Review"',
     "fields": ["Priority", "Repository"]},
    {"name": "Active", "layout": "board",
     "filter": 'status:"Ready","In Progress","PR Review","QA / Verification"',
     "fields": ["Priority", "Repository", "Agent role"]},
    {"name": "Pipeline", "layout": "board",
     "filter": '-status:"Cancelled"',
     "fields": ["Priority", "Repository"]},
    {"name": "Backlog", "layout": "table",
     "filter": 'status:"Backlog","Discovery","Planning"',
     "fields": ["Status", "Priority", "Repository", "Task type", "Complexity"]},
    {"name": "Roadmap", "layout": "roadmap",
     "filter": '-status:"Done","Cancelled"',
     "fields": []},
    {"name": "All fields", "layout": "table", "filter": "",
     "fields": ["Status", "Priority", "Repository", "Task type", "Agent role",
                "Agent session", "Complexity", "Risk", "Target date", "Approval",
                "Milestone", "Linked pull requests", "Labels"]},
]

DEFAULTS = {
    "agent": "claude",
    "cpus": 8,
    "memory": "16g",
    "token_days": 90,
    "agent_email": "agent@sandbox.local",
    "workspace_dir": "/home/agent/workspace",
}

# What the agent's token may do. Nothing else is granted: no Administration
# (settings, rulesets, deleting the repo), no Workflows, no Secrets.
AGENT_TOKEN_PERMISSIONS = {"contents": "write", "pull_requests": "write", "issues": "write"}

RULESET_NAME = "agentsetup: protect default branch"
BOARD_SECRET = "BOARD_TOKEN"
BOOTSTRAP_BRANCH_PREFIX = "agentsetup/bootstrap-"
VIEWS_API_VERSION = "2026-03-10"

# =============================================================================
# Plumbing
# =============================================================================

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
PROJECTS = ROOT / "projects"
BOARD_FILE = ROOT / "board.toml"

console = Console()


class StepError(Exception):
    """A step could not finish. The wizard reports it and offers to carry on."""


class Abort(Exception):
    """The user chose to stop."""


@dataclass
class Ctx:
    dry_run: bool = False
    yes: bool = False
    gh: str = "gh"
    sbx: str | None = None
    login: str = ""
    user_id: int = 0
    scopes: set[str] = field(default_factory=set)


@dataclass
class Report:
    rows: list[tuple[str, str, str]] = field(default_factory=list)

    def add(self, title: str, state: str, note: str = "") -> None:
        self.rows.append((title, state, note))

    def show(self, heading: str) -> None:
        style = {"done": "green", "already": "green", "pending": "yellow",
                 "skipped": "dim", "failed": "red", "dry-run": "yellow"}
        table = Table(title=heading, title_justify="left", show_lines=False)
        table.add_column("Step")
        table.add_column("Result")
        table.add_column("Note", overflow="fold")
        for title, state, note in self.rows:
            table.add_row(title, f"[{style.get(state, 'white')}]{state}[/]", escape(note))
        console.print()
        console.print(table)


def show_cmd(cmd: list[str]) -> str:
    return " ".join(shlex.quote(str(c)) for c in cmd)


def sh(ctx: Ctx, cmd: list[str], *, mutate: bool = False, check: bool = True,
       stdin: str | None = None, interactive: bool = False,
       display: str | None = None) -> subprocess.CompletedProcess:
    """Run a command. `mutate` marks commands that change something, so that
    --dry-run prints them instead of running them."""
    shown = display or show_cmd(cmd)
    if mutate and ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would run: [dim]{escape(shown)}[/]")
        return subprocess.CompletedProcess(cmd, 0, "", "")
    if mutate:
        console.print(f"  [dim]$ {escape(shown)}[/]")
    try:
        if interactive:
            done = subprocess.run(cmd)
            cp = subprocess.CompletedProcess(cmd, done.returncode, "", "")
        else:
            cp = subprocess.run(cmd, input=stdin, capture_output=True, text=True,
                                encoding="utf-8", errors="replace")
    except FileNotFoundError as exc:
        raise StepError(f"Command not found: {cmd[0]}") from exc
    if check and cp.returncode != 0:
        detail = (cp.stderr or cp.stdout or "").strip()
        raise StepError(f"`{shown}` failed (exit {cp.returncode}).\n{detail}")
    return cp


def rest(ctx: Ctx, method: str, path: str, body: dict | None = None, *,
         mutate: bool = False, missing_ok: bool = False,
         headers: list[str] | None = None):
    """Call the GitHub REST API through gh. Returns parsed JSON, or None for a
    404 when missing_ok is set, or None in dry-run for a mutating call."""
    cmd = [ctx.gh, "api", "--method", method, path]
    for h in headers or []:
        cmd += ["-H", h]
    if body is not None:
        cmd += ["--input", "-"]
    cp = sh(ctx, cmd, mutate=mutate, check=False,
            stdin=json.dumps(body) if body is not None else None)
    if mutate and ctx.dry_run:
        return None
    if cp.returncode != 0:
        detail = (cp.stderr or cp.stdout or "").strip()
        if missing_ok and "HTTP 404" in detail:
            return None
        raise StepError(f"GitHub API {method} {path} failed.\n{detail}")
    out = cp.stdout.strip()
    return json.loads(out) if out else {}


def graphql(ctx: Ctx, query: str, variables: dict | None = None, *,
            mutate: bool = False, what: str = ""):
    """Call the GitHub GraphQL API through gh. Returns the `data` object, or
    None in dry-run for a mutation."""
    if mutate and ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would {escape(what or 'call GraphQL')}")
        return None
    if mutate and what:
        console.print(f"  [dim]{escape(what)}[/]")
    body = json.dumps({"query": query, "variables": variables or {}})
    cp = sh(ctx, [ctx.gh, "api", "graphql", "--input", "-"], check=False, stdin=body)
    try:
        payload = json.loads(cp.stdout) if cp.stdout.strip() else {}
    except json.JSONDecodeError:
        payload = {}
    if cp.returncode != 0 or payload.get("errors"):
        errors = payload.get("errors") or []
        detail = "; ".join(e.get("message", "") for e in errors) or (cp.stderr or "").strip()
        raise StepError(f"GitHub GraphQL call failed ({what or 'query'}).\n{detail}")
    return payload.get("data") or {}


# ----- prompts ---------------------------------------------------------------

def ask_confirm(ctx: Ctx, message: str, default: bool = True) -> bool:
    if ctx.yes:
        return default
    answer = questionary.confirm(message, default=default).ask()
    if answer is None:
        raise Abort()
    return answer


def ask_text(ctx: Ctx, message: str, default: str = "", validate=None) -> str:
    if ctx.yes:
        return default
    answer = questionary.text(message, default=default, validate=validate).ask()
    if answer is None:
        raise Abort()
    return answer.strip()


def ask_select(ctx: Ctx, message: str, choices: list[str], default: str | None = None) -> str:
    if ctx.yes:
        return default or choices[0]
    answer = questionary.select(message, choices=choices, default=default).ask()
    if answer is None:
        raise Abort()
    return answer


def ask_done(ctx: Ctx, message: str = "Is this done?") -> bool:
    """For steps only a person can do. Never auto-confirmed."""
    if ctx.yes or ctx.dry_run:
        return False
    answer = questionary.confirm(message, default=True).ask()
    if answer is None:
        raise Abort()
    return answer


def heading(text: str) -> None:
    console.print()
    console.rule(f"[bold]{escape(text)}[/]", align="left")


def note(text: str) -> None:
    console.print(Panel(text, border_style="cyan", expand=False))


def open_url(ctx: Ctx, url: str) -> None:
    console.print(f"  Opening: [link={url}]{escape(url)}[/link]")
    if ctx.dry_run or ctx.yes:
        return
    try:
        webbrowser.open(url)
    except Exception:  # noqa: BLE001 - a missing browser must not stop the wizard
        console.print("  (Could not open a browser. Copy the link above.)")


def run_step(ctx: Ctx, report: Report, title: str, fn) -> None:
    heading(title)
    try:
        state, detail = fn()
    except StepError as exc:
        console.print(f"[red]This step did not finish.[/]\n{escape(str(exc))}")
        report.add(title, "failed", str(exc).splitlines()[0])
        if not ask_confirm(ctx, "Continue with the remaining steps?", True):
            raise Abort() from exc
        return
    colour = {"done": "green", "already": "green"}.get(state, "yellow")
    console.print(f"  [{colour}]{state}[/] {escape(detail)}")
    report.add(title, state, detail)


# =============================================================================
# Preflight
# =============================================================================

def preflight(ctx: Ctx, grant: bool = True) -> None:
    heading("Checking tools")
    gh = shutil.which("gh")
    if not gh:
        raise StepError("GitHub CLI (`gh`) is not installed or not on PATH.\n"
                        "Install it from https://cli.github.com, run `gh auth login`, then re-run.")
    ctx.gh = gh
    ctx.sbx = shutil.which("sbx")

    cp = sh(ctx, [ctx.gh, "api", "-i", "user"], check=False)
    if cp.returncode != 0:
        raise StepError("`gh` is not signed in. Run `gh auth login`, then re-run.\n"
                        + (cp.stderr or "").strip())
    head, _, body = cp.stdout.replace("\r\n", "\n").partition("\n\n")
    user = json.loads(body)
    ctx.login, ctx.user_id = user["login"], int(user["id"])
    for line in head.splitlines():
        if line.lower().startswith("x-oauth-scopes:"):
            ctx.scopes = {s.strip() for s in line.split(":", 1)[1].split(",") if s.strip()}

    console.print(f"  gh   signed in as [bold]{escape(ctx.login)}[/]")
    if ctx.sbx:
        console.print("  sbx  found. Sandbox steps are available on this computer.")
    else:
        console.print("  sbx  [yellow]not found[/]. GitHub steps only; run this again on the "
                      "computer that has sbx for the sandbox steps.")

    if not ctx.scopes:
        console.print("  [yellow]Could not read gh's permissions.[/] If a later step is refused, run:\n"
                      "    gh auth refresh -h github.com -s project,workflow")
        return
    missing = {"project", "workflow", "repo"} - ctx.scopes
    if not missing:
        return
    wanted = ",".join(sorted(missing))
    console.print(f"  gh is missing permission for: [yellow]{wanted}[/]\n"
                  "  project = manage the board, workflow = add the label-sync workflow file.")
    if ctx.dry_run or not grant:
        console.print(f"  To grant them: gh auth refresh -h github.com -s {wanted}")
        return
    if ask_confirm(ctx, "Grant them now? (gh opens your browser)", True):
        sh(ctx, [ctx.gh, "auth", "refresh", "-h", "github.com", "-s", wanted],
           mutate=True, interactive=True)
        ctx.scopes |= missing


# =============================================================================
# Board (one-time)
# =============================================================================

Q_VIEWER_PROJECTS = """
query { viewer { id login projectsV2(first: 100) { nodes { id number title url closed } } } }
"""

Q_PROJECT_FIELDS = """
query($id: ID!) {
  node(id: $id) {
    ... on ProjectV2 {
      items(first: 1) { totalCount }
      fields(first: 100) {
        nodes {
          ... on ProjectV2FieldCommon { id name dataType }
          ... on ProjectV2SingleSelectField { options { id name color description } }
        }
      }
    }
  }
}
"""

Q_PROJECT_VIEW_IDS = """
query($id: ID!) {
  node(id: $id) {
    ... on ProjectV2 {
      views(first: 50) { nodes { name } }
      fields(first: 100) {
        nodes {
          ... on ProjectV2Field { name databaseId }
          ... on ProjectV2SingleSelectField { name databaseId }
          ... on ProjectV2IterationField { name databaseId }
        }
      }
    }
  }
}
"""

M_CREATE_PROJECT = """
mutation($owner: ID!, $title: String!) {
  createProjectV2(input: {ownerId: $owner, title: $title}) { projectV2 { id number url title } }
}
"""

M_CREATE_FIELD = """
mutation($input: CreateProjectV2FieldInput!) {
  createProjectV2Field(input: $input) { projectV2Field { ... on ProjectV2FieldCommon { id name } } }
}
"""

M_UPDATE_FIELD = """
mutation($input: UpdateProjectV2FieldInput!) {
  updateProjectV2Field(input: $input) { projectV2Field { ... on ProjectV2FieldCommon { id name } } }
}
"""


def load_board() -> dict | None:
    if not BOARD_FILE.exists():
        return None
    return tomllib.loads(BOARD_FILE.read_text(encoding="utf-8"))


def save_board(ctx: Ctx, board: dict) -> None:
    if ctx.dry_run:
        return
    BOARD_FILE.write_bytes(tomli_w.dumps(board).encode("utf-8"))


def step_board_exists(ctx: Ctx, state: dict):
    data = graphql(ctx, Q_VIEWER_PROJECTS)
    viewer = data["viewer"]
    for node in viewer["projectsV2"]["nodes"]:
        if node and node["title"] == BOARD_TITLE and not node["closed"]:
            previous = state.get("board") or {}
            state["board"] = {"owner": viewer["login"], "user_id": ctx.user_id,
                              "number": node["number"], "id": node["id"], "url": node["url"],
                              "title": BOARD_TITLE}
            if previous.get("id") == node["id"] and previous.get("settings_checked"):
                state["board"]["settings_checked"] = True
            save_board(ctx, state["board"])
            return "already", f"{BOARD_TITLE} is project #{node['number']}: {node['url']}"
    created = graphql(ctx, M_CREATE_PROJECT, {"owner": viewer["id"], "title": BOARD_TITLE},
                      mutate=True, what=f'create the project "{BOARD_TITLE}" on your account')
    if created is None:
        return "dry-run", "the board does not exist yet, so the steps below only list what they would add"
    project = created["createProjectV2"]["projectV2"]
    state["board"] = {"owner": viewer["login"], "user_id": ctx.user_id, "number": project["number"],
                      "id": project["id"], "url": project["url"], "title": BOARD_TITLE}
    save_board(ctx, state["board"])
    return "done", f"created project #{project['number']}: {project['url']}"


def fetch_fields(ctx: Ctx, project_id: str) -> tuple[dict[str, dict], int]:
    data = graphql(ctx, Q_PROJECT_FIELDS, {"id": project_id})
    node = data["node"]
    fields = {f["name"]: f for f in node["fields"]["nodes"] if f and f.get("name")}
    return fields, node["items"]["totalCount"]


def merged_options(existing: list[dict], wanted: list[dict], renames: dict[str, str]) -> tuple[list[dict], bool]:
    """Build the option list to send. Options that already exist keep their id,
    so cards that use them keep their value. Options that exist on the board but
    are not in CONFIG are kept at the end rather than deleted."""
    by_name = {o["name"]: o for o in existing}
    for old, new in renames.items():
        if old in by_name and new not in by_name:
            by_name[new] = by_name.pop(old)
    result, used = [], set()
    for w in wanted:
        entry = {"name": w["name"], "color": w["color"], "description": w["description"]}
        current = by_name.get(w["name"])
        if current:
            entry["id"] = current["id"]
            used.add(current["id"])
        result.append(entry)
    for o in existing:
        if o["id"] not in used:
            result.append({"id": o["id"], "name": o["name"], "color": o["color"],
                           "description": o.get("description") or ""})

    def shape(items):
        return [(o["name"], o["color"], o.get("description") or "") for o in items]

    return result, shape(result) != shape(existing)


def step_status_options(ctx: Ctx, state: dict):
    board = state.get("board")
    if not board:
        names = ", ".join(s["name"] for s in STATUSES)
        return "dry-run", f"would set Status to: {names}"
    fields, _ = fetch_fields(ctx, board["id"])
    status = fields.get("Status")
    if not status:
        raise StepError("The project has no Status field, which is unexpected for a new project.")
    options, changed = merged_options(status.get("options") or [], STATUSES, RENAME_DEFAULT_OPTIONS)
    if not changed:
        return "already", f"{len(STATUSES)} statuses in place"
    result = graphql(ctx, M_UPDATE_FIELD, {"input": {"fieldId": status["id"], "singleSelectOptions": options}},
                     mutate=True, what="set the Status options: " + ", ".join(o["name"] for o in options))
    return ("dry-run" if result is None else "done"), f"{len(options)} statuses"


def step_custom_fields(ctx: Ctx, state: dict):
    board = state.get("board")
    if not board:
        return "dry-run", "would add: " + ", ".join(f["name"] for f in FIELDS)
    fields, _ = fetch_fields(ctx, board["id"])
    created, updated, dry = [], [], False
    for spec in FIELDS:
        wanted = [{"name": n, "color": c, "description": d} for n, c, d in spec.get("options", [])]
        current = fields.get(spec["name"])
        if current is None:
            payload = {"projectId": board["id"], "dataType": spec["type"], "name": spec["name"]}
            if wanted:
                payload["singleSelectOptions"] = wanted
            result = graphql(ctx, M_CREATE_FIELD, {"input": payload}, mutate=True,
                             what=f'add the field "{spec["name"]}"')
            dry = dry or result is None
            created.append(spec["name"])
        elif wanted:
            options, changed = merged_options(current.get("options") or [], wanted, {})
            if changed:
                result = graphql(ctx, M_UPDATE_FIELD,
                                 {"input": {"fieldId": current["id"], "singleSelectOptions": options}},
                                 mutate=True, what=f'update the options of "{spec["name"]}"')
                dry = dry or result is None
                updated.append(spec["name"])
    if not created and not updated:
        return "already", f"{len(FIELDS)} custom fields in place"
    parts = []
    if created:
        parts.append("added " + ", ".join(created))
    if updated:
        parts.append("updated " + ", ".join(updated))
    return ("dry-run" if dry else "done"), "; ".join(parts)


def step_views(ctx: Ctx, state: dict):
    board = state.get("board")
    if not board:
        return "dry-run", "would add views: " + ", ".join(v["name"] for v in VIEWS)
    try:
        data = graphql(ctx, Q_PROJECT_VIEW_IDS, {"id": board["id"]})["node"]
        have = {v["name"] for v in data["views"]["nodes"] if v}
        ids = {f["name"]: f["databaseId"] for f in data["fields"]["nodes"]
               if f and f.get("name") and f.get("databaseId")}
    except (StepError, KeyError, TypeError) as exc:
        return manual_views(ctx, VIEWS, f"could not read the board's views ({exc})")

    missing = [v for v in VIEWS if v["name"] not in have]
    if not missing:
        return "already", f"{len(VIEWS)} views in place"

    made, failed, why = [], [], ""
    for view in missing:
        body = {"name": view["name"], "layout": view["layout"]}
        if view["filter"]:
            body["filter"] = view["filter"]
        visible = [ids[n] for n in view["fields"] if n in ids]
        if visible and view["layout"] != "roadmap":
            body["visible_fields"] = visible
        if ctx.dry_run:
            console.print(f"  [yellow]dry-run[/] would add the {view['layout']} view \"{escape(view['name'])}\"")
            made.append(view["name"])
            continue
        ok = False
        console.print(f"  [dim]add the {view['layout']} view \"{escape(view['name'])}\"[/]")
        for owner in (str(board["user_id"]), board["owner"]):
            try:
                rest(ctx, "POST", f"users/{owner}/projectsV2/{board['number']}/views", body,
                     headers=[f"X-GitHub-Api-Version: {VIEWS_API_VERSION}"])
                ok = True
                break
            except StepError as exc:
                why = str(exc).splitlines()[-1]
        (made if ok else failed).append(view["name"])
    if ctx.dry_run:
        return "dry-run", "would add: " + ", ".join(made)
    if failed:
        return manual_views(ctx, [v for v in VIEWS if v["name"] in failed],
                            f"GitHub refused to create them by API ({why})")
    return "done", "added " + ", ".join(made)


def manual_views(ctx: Ctx, views: list[dict], reason: str):
    table = Table(title="Create these views by hand", title_justify="left")
    table.add_column("Name")
    table.add_column("Layout")
    table.add_column("Filter (paste into the filter bar)")
    table.add_column("Show these fields")
    for v in views:
        table.add_row(v["name"], v["layout"], v["filter"] or "(none)", ", ".join(v["fields"]) or "(default)")
    console.print(f"  {escape(reason)}")
    console.print(table)
    console.print("  On the board: click [bold]+ New view[/], pick the layout, paste the filter, "
                  "then use the view menu to choose fields and save.")
    if ask_done(ctx, "Have you created these views?"):
        return "done", "created by hand"
    return "pending", "create the views listed above"


def step_board_settings(ctx: Ctx, state: dict):
    board = state.get("board") or {}
    if board.get("settings_checked"):
        return "already", "confirmed on an earlier run"
    url = board.get("url", "(the board URL)")
    note("Two things on the board are worth doing by hand, once:\n\n"
         f"1. Open {url}\n"
         "2. Settings (the ... menu, top right) -> make sure Visibility is [bold]Private[/].\n"
         "3. Open the [bold]Needs me[/] view and drag its tab to the first position,\n"
         "   so the board opens on what is waiting for you.\n\n"
         "You do not need GitHub's built-in project workflows. The label-sync\n"
         "workflow that this wizard adds to each repo handles adding cards and\n"
         "setting Done.")
    if ask_done(ctx):
        if board:
            board["settings_checked"] = True
            save_board(ctx, board)
        return "done", ""
    return "pending", "check visibility and put 'Needs me' first"


def cmd_board(ctx: Ctx) -> None:
    preflight(ctx)
    report, state = Report(), {}
    saved = load_board()
    if saved:
        state["board"] = saved
    run_step(ctx, report, f'Project board "{BOARD_TITLE}"', lambda: step_board_exists(ctx, state))
    run_step(ctx, report, "Status column", lambda: step_status_options(ctx, state))
    run_step(ctx, report, "Custom fields", lambda: step_custom_fields(ctx, state))
    run_step(ctx, report, "Views", lambda: step_views(ctx, state))
    run_step(ctx, report, "Board settings (by hand)", lambda: step_board_settings(ctx, state))
    report.show("Board")
    if state.get("board") and not ctx.dry_run:
        console.print(f"\nBoard details saved to {BOARD_FILE.name}. Next: [bold]uv run agentsetup.py project[/]")


# =============================================================================
# Project (per repo)
# =============================================================================

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
MEMORY_RE = re.compile(r"^[0-9]+[mg]$")


def project_file(name: str) -> Path:
    return PROJECTS / f"{name}.toml"


def list_projects() -> list[dict]:
    if not PROJECTS.exists():
        return []
    out = []
    for path in sorted(PROJECTS.glob("*.toml")):
        out.append(tomllib.loads(path.read_text(encoding="utf-8")))
    return out


def save_project(ctx: Ctx, cfg: dict) -> None:
    if ctx.dry_run:
        return
    PROJECTS.mkdir(exist_ok=True)
    project_file(cfg["name"]).write_bytes(tomli_w.dumps(cfg).encode("utf-8"))


def mark(ctx: Ctx, cfg: dict, key: str, value=True) -> None:
    cfg.setdefault("progress", {})[key] = value
    save_project(ctx, cfg)


def choose_project(ctx: Ctx, repo_arg: str | None, allow_new: bool = True) -> dict:
    existing = list_projects()
    if repo_arg:
        for cfg in existing:
            if repo_arg in (cfg["repo"], cfg["name"]):
                return cfg
    if not allow_new:
        if not existing or repo_arg:
            raise StepError("No saved project matches. Run `uv run agentsetup.py status` to list them.")
        choices = [f"{c['name']}  ({c['repo']})" for c in existing]
        return existing[choices.index(ask_select(ctx, "Which project?", choices))]
    if repo_arg:
        if not REPO_RE.match(repo_arg):
            raise StepError(f'"{repo_arg}" is not a saved project or an owner/repo name.')
        return new_project(ctx, repo_arg)
    if existing and not ctx.yes:
        choices = [f"{c['name']}  ({c['repo']})" for c in existing] + ["Set up a new project"]
        picked = ask_select(ctx, "Which project?", choices)
        if picked != choices[-1]:
            return existing[choices.index(picked)]
    repo = ask_text(ctx, "GitHub repository (owner/name):", f"{ctx.login}/",
                    validate=lambda v: bool(REPO_RE.match(v.strip())) or "Use the form owner/name")
    if not REPO_RE.match(repo):
        raise StepError("A repository in the form owner/name is required.")
    return new_project(ctx, repo)


def new_project(ctx: Ctx, repo: str) -> dict:
    short = repo.split("/", 1)[1]
    heading(f"New project: {repo}")
    console.print("  These answers are saved in projects/ so a re-run or a rebuild asks nothing.")
    name = ask_text(ctx, "Sandbox name:", short,
                    validate=lambda v: bool(NAME_RE.match(v.strip())) or "Letters, numbers, . + - only")
    cpus = ask_text(ctx, "CPU cores for the sandbox:", str(DEFAULTS["cpus"]),
                    validate=lambda v: v.strip().isdigit() or "A whole number")
    memory = ask_text(ctx, "Memory for the sandbox (for example 16g):", DEFAULTS["memory"],
                      validate=lambda v: bool(MEMORY_RE.match(v.strip())) or "Like 8g or 16g")
    agent_name = ask_text(ctx, "Name the agent's commits are made under:", f"{name}-agent")
    allow = ask_text(ctx, "Extra hosts the sandbox may reach (comma separated, blank for none):", "")
    cfg = {
        "repo": repo,
        "name": name,
        "agent": DEFAULTS["agent"],
        "cpus": int(cpus),
        "memory": memory,
        "agent_name": agent_name,
        "agent_email": DEFAULTS["agent_email"],
        "token_days": DEFAULTS["token_days"],
        "workspace_dir": DEFAULTS["workspace_dir"],
        "network_allow": [h.strip() for h in allow.split(",") if h.strip()],
        "progress": {},
    }
    save_project(ctx, cfg)
    return cfg


# ----- GitHub steps ----------------------------------------------------------

def step_repo_access(ctx: Ctx, cfg: dict, state: dict):
    info = rest(ctx, "GET", f"repos/{cfg['repo']}")
    if not (info.get("permissions") or {}).get("admin"):
        raise StepError(f"You need admin rights on {cfg['repo']} to add rulesets and secrets.")
    state["repo"] = {"node_id": info["node_id"], "default_branch": info["default_branch"],
                     "private": info["private"]}
    kind = "private" if info["private"] else "public"
    return "done", f"checked: {kind} repository, default branch {info['default_branch']}, you are an admin"


def all_labels() -> list[tuple[str, str, str]]:
    status = [(s["label"], LABEL_COLOR[s["color"]], f"Board status: {s['name']}. {s['description']}")
              for s in STATUSES if s["label"]]
    return status + LABELS


def step_labels(ctx: Ctx, cfg: dict):
    wanted = all_labels()
    have = rest(ctx, "GET", f"repos/{cfg['repo']}/labels?per_page=100")
    current = {l["name"]: (l["color"].upper(), l.get("description") or "") for l in have}
    todo = [l for l in wanted if current.get(l[0]) != (l[1].upper(), l[2][:100])]
    if not todo:
        return "already", f"{len(wanted)} labels in place"
    names = ", ".join(l[0] for l in todo)
    if ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would add or update: {escape(names)}")
        return "dry-run", f"{len(todo)} labels"
    for name, color, description in todo:
        sh(ctx, [ctx.gh, "label", "create", name, "--repo", cfg["repo"], "--color", color,
                 "--description", description[:100], "--force"])
    console.print(f"  [dim]{escape(names)}[/]")
    return "done", f"{len(todo)} labels added or updated"


def step_ruleset(ctx: Ctx, cfg: dict):
    existing = rest(ctx, "GET", f"repos/{cfg['repo']}/rulesets")
    for rs in existing:
        if rs.get("name") == RULESET_NAME:
            return "already", "default branch cannot be deleted or force-pushed"
    body = {
        "name": RULESET_NAME,
        "target": "branch",
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}],
    }
    try:
        rest(ctx, "POST", f"repos/{cfg['repo']}/rulesets", body, mutate=True)
    except StepError as exc:
        raise StepError(f"{exc}\nRulesets on private repositories need GitHub Pro. "
                        "If the account is on Pro, check that gh is signed in as the repo owner.") from exc
    return ("dry-run" if ctx.dry_run else "done"), "default branch protected from deletion and force-push"


Q_REPO_PROJECTS = """
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) { projectsV2(first: 50) { nodes { id } } }
}
"""

M_LINK = """
mutation($project: ID!, $repo: ID!) {
  linkProjectV2ToRepository(input: {projectId: $project, repositoryId: $repo}) { repository { id } }
}
"""


def step_link_board(ctx: Ctx, cfg: dict, state: dict, board: dict):
    owner, name = cfg["repo"].split("/", 1)
    data = graphql(ctx, Q_REPO_PROJECTS, {"owner": owner, "name": name})
    linked = {n["id"] for n in data["repository"]["projectsV2"]["nodes"] if n}
    if board["id"] in linked:
        return "already", f"linked to {board['title']}"
    result = graphql(ctx, M_LINK, {"project": board["id"], "repo": state["repo"]["node_id"]},
                     mutate=True, what=f"link {cfg['repo']} to {board['title']}")
    return ("dry-run" if result is None else "done"), "the board now shows on the repo's Projects tab"


def render_templates(cfg: dict, board: dict) -> dict[str, str]:
    """Return {path in the project repo: file content}."""
    sync = {
        "owner": board["owner"],
        "number": board["number"],
        "status": {s["label"]: s["name"] for s in STATUSES if s["label"]},
        "fields": {f["name"]: f["from_labels"] for f in FIELDS if f.get("from_labels")},
        "onOpen": STATUS_ON_OPEN,
        "onReopen": STATUS_ON_REOPEN,
        "onCompleted": STATUS_ON_COMPLETED,
    }
    approvals = next(f for f in FIELDS if f["name"] == "Approval")["options"]
    values = {
        "__BOARD_CONFIG_JSON__": json.dumps(sync, separators=(",", ":")),
        "__BOARD_SECRET__": BOARD_SECRET,
        "__APPROVAL_OPTIONS__": "\n".join(f"        - {name}" for name, _, _ in approvals),
    }
    mapping = {
        "board-sync.yml": ".github/workflows/board-sync.yml",
        "task.yml": ".github/ISSUE_TEMPLATE/task.yml",
        "pull_request_template.md": ".github/pull_request_template.md",
    }
    out = {}
    for source, target in mapping.items():
        text = (TEMPLATES / source).read_text(encoding="utf-8").replace("\r\n", "\n")
        for key, value in values.items():
            text = text.replace(key, value)
        out[target] = text
    return out


def get_file(ctx: Ctx, repo: str, path: str, ref: str) -> tuple[str, str] | None:
    info = rest(ctx, "GET", f"repos/{repo}/contents/{path}?ref={ref}", missing_ok=True)
    if not info or isinstance(info, list):
        return None
    text = base64.b64decode(info.get("content") or "").decode("utf-8", errors="replace")
    return info["sha"], text.replace("\r\n", "\n")


def step_repo_files(ctx: Ctx, cfg: dict, state: dict, board: dict):
    repo, base = cfg["repo"], state["repo"]["default_branch"]
    files = render_templates(cfg, board)
    changed = {}
    for path, text in files.items():
        current = get_file(ctx, repo, path, base)
        if current is None or current[1] != text:
            changed[path] = (text, current[0] if current else None)
    if not changed:
        return "already", "workflow and templates are on the default branch"

    prs = json.loads(sh(ctx, [ctx.gh, "pr", "list", "--repo", repo, "--state", "open",
                              "--json", "url,headRefName"]).stdout or "[]")
    for pr in prs:
        if pr["headRefName"].startswith(BOOTSTRAP_BRANCH_PREFIX):
            console.print(f"  An earlier pull request from this wizard is still open: {pr['url']}")
            if ask_done(ctx, "Have you merged it?"):
                return "done", "merged; re-run later to confirm nothing else changed"
            return "pending", f"review and merge {pr['url']}"

    branch = BOOTSTRAP_BRANCH_PREFIX + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    console.print("  Files to add or update: " + ", ".join(changed))
    if ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would push them to a new branch {branch} and open a pull request")
        return "dry-run", f"{len(changed)} files in a pull request"
    sha = rest(ctx, "GET", f"repos/{repo}/git/ref/heads/{base}")["object"]["sha"]
    rest(ctx, "POST", f"repos/{repo}/git/refs", {"ref": f"refs/heads/{branch}", "sha": sha}, mutate=True)
    for path, (text, old_sha) in changed.items():
        body = {"message": f"agentsetup: add {path}", "branch": branch,
                "content": base64.b64encode(text.encode("utf-8")).decode("ascii")}
        if old_sha:
            body["sha"] = old_sha
        rest(ctx, "PUT", f"repos/{repo}/contents/{path}", body, mutate=True)
    pr_body = ("Added by the agentsetup wizard.\n\n"
               "- `.github/workflows/board-sync.yml` mirrors issue labels onto the project board.\n"
               "- `.github/ISSUE_TEMPLATE/task.yml` is the task template with acceptance criteria.\n"
               "- `.github/pull_request_template.md` is the pull request checklist.\n\n"
               f"The workflow needs the `{BOARD_SECRET}` secret, which the wizard sets up next.")
    cp = sh(ctx, [ctx.gh, "pr", "create", "--repo", repo, "--base", base, "--head", branch,
                  "--title", "agentsetup: board sync workflow and templates", "--body", pr_body],
            mutate=True, display=f"gh pr create --repo {repo} --base {base} --head {branch}")
    url = cp.stdout.strip().splitlines()[-1] if cp.stdout.strip() else "(see the repo's pull requests)"
    console.print(f"  Pull request: {url}")
    note("Read the pull request, then merge it yourself.\n"
         "The label sync starts working once it is on the default branch.")
    if ask_done(ctx, "Have you merged it?"):
        return "done", f"merged {url}"
    return "pending", f"review and merge {url}"


def step_board_secret(ctx: Ctx, cfg: dict):
    secrets = json.loads(sh(ctx, [ctx.gh, "secret", "list", "--repo", cfg["repo"],
                                  "--json", "name"]).stdout or "[]")
    if any(s["name"] == BOARD_SECRET for s in secrets):
        return "already", f"{BOARD_SECRET} is set on the repo"
    url = "https://github.com/settings/tokens/new?" + urlencode(
        {"scopes": "project,repo", "description": "agentsetup board sync"})
    note(f"The label-sync workflow needs a token of its own, stored as the repo secret [bold]{BOARD_SECRET}[/].\n\n"
         "[bold]What this token can reach:[/] it is a classic token with the [bold]project[/] and [bold]repo[/] scopes,\n"
         "so it can read and write every repository on your account, not only this one.\n"
         "GitHub offers nothing narrower for a board that lives on a personal account.\n"
         "It is stored encrypted in the repo's Actions secrets. The agent's own token cannot\n"
         "read secrets or change workflow files, so the agent cannot get at it.\n\n"
         "1. A page opens with the scopes filled in. Pick an expiry (90 days is a fair default).\n"
         "2. Click Generate token and copy it. Keep a copy in your password manager:\n"
         "   the same token can be reused for your other project repos.\n"
         "3. Come back here. gh will ask you to paste it.")
    if ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would open {url}")
        console.print(f"  [yellow]dry-run[/] would run: gh secret set {BOARD_SECRET} --repo {cfg['repo']}")
        return "dry-run", "token page, then gh asks for the token"
    if ctx.yes:
        return "pending", f"run: gh secret set {BOARD_SECRET} --repo {cfg['repo']}"
    if not ask_confirm(ctx, "Create the token now?", True):
        return "pending", f"run later: gh secret set {BOARD_SECRET} --repo {cfg['repo']}"
    open_url(ctx, url)
    questionary.press_any_key_to_continue("Press any key once you have copied the token...").ask()
    sh(ctx, [ctx.gh, "secret", "set", BOARD_SECRET, "--repo", cfg["repo"]], mutate=True, interactive=True)
    mark(ctx, cfg, "board_token_set", dt.date.today().isoformat())
    return "done", f"{BOARD_SECRET} stored on the repo"


M_ADD_ITEM = """
mutation($project: ID!, $content: ID!) {
  addProjectV2ItemById(input: {projectId: $project, contentId: $content}) {
    item { id fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } } }
  }
}
"""

M_SET_SELECT = """
mutation($project: ID!, $item: ID!, $field: ID!, $option: String!) {
  updateProjectV2ItemFieldValue(input: {projectId: $project, itemId: $item, fieldId: $field,
    value: {singleSelectOptionId: $option}}) { projectV2Item { id } }
}
"""


def step_existing_issues(ctx: Ctx, cfg: dict, board: dict):
    if cfg.get("progress", {}).get("issues_added"):
        return "already", "open issues were added on an earlier run"
    items = rest(ctx, "GET", f"repos/{cfg['repo']}/issues?state=open&per_page=100")
    issues = [i for i in items if "pull_request" not in i]
    if not issues:
        mark(ctx, cfg, "issues_added")
        return "done", "no open issues to add"
    if not ask_confirm(ctx, f"Add the {len(issues)} open issues to the board as {STATUS_ON_OPEN}?", True):
        return "skipped", "left off the board"
    fields, _ = fetch_fields(ctx, board["id"])
    status = fields["Status"]
    option = next((o for o in status.get("options") or [] if o["name"] == STATUS_ON_OPEN), None)
    count = 0
    for issue in issues:
        added = graphql(ctx, M_ADD_ITEM, {"project": board["id"], "content": issue["node_id"]},
                        mutate=True, what=f"add issue #{issue['number']} to the board")
        if added is None:
            continue
        item = added["addProjectV2ItemById"]["item"]
        if option and not item.get("fieldValueByName"):
            graphql(ctx, M_SET_SELECT, {"project": board["id"], "item": item["id"],
                                        "field": status["id"], "option": option["id"]}, mutate=True)
        count += 1
    if ctx.dry_run:
        return "dry-run", f"{len(issues)} issues"
    mark(ctx, cfg, "issues_added")
    return "done", f"{count} issues added"


# ----- Sandbox steps ---------------------------------------------------------

# Progress that lives inside a sandbox and is lost when it is removed.
SANDBOX_STATE_KEYS = ["network_allow", "cloned", "claude_login", "ssh_checked", "orca_target", "smoke_test"]


def sandbox_names(ctx: Ctx) -> set[str]:
    cp = sh(ctx, [ctx.sbx, "ls", "-q"], check=False)
    return {line.strip() for line in cp.stdout.splitlines() if line.strip()}


def step_sandbox_create(ctx: Ctx, cfg: dict):
    if cfg["name"] in sandbox_names(ctx):
        return "already", f"sandbox {cfg['name']} exists"
    sh(ctx, [ctx.sbx, "create", "--name", cfg["name"], "--cpus", str(cfg["cpus"]),
             "--memory", cfg["memory"], cfg["agent"]], mutate=True)
    if ctx.dry_run:
        return "dry-run", f"{cfg['name']}: {cfg['cpus']} cores, {cfg['memory']}, no host folders attached"
    # A new sandbox has nothing inside it yet, so forget what an earlier one had.
    progress = cfg.setdefault("progress", {})
    rebuilt = any([progress.pop(key, None) for key in SANDBOX_STATE_KEYS])  # list: pop every key
    save_project(ctx, cfg)
    extra = " This replaces an earlier sandbox, so the in-sandbox steps run again." if rebuilt else ""
    return "done", f"{cfg['name']}: {cfg['cpus']} cores, {cfg['memory']}, no host folders attached.{extra}"


def agent_token_url(cfg: dict) -> str:
    owner = cfg["repo"].split("/", 1)[0]
    params = {"name": f"agent-{cfg['name']}"[:40],
              "description": f"Agent token for {cfg['repo']}. Created with agentsetup.",
              "target_name": owner, "expires_in": str(cfg["token_days"])}
    params.update(AGENT_TOKEN_PERMISSIONS)
    return "https://github.com/settings/personal-access-tokens/new?" + urlencode(params)


def token_age(cfg: dict) -> tuple[dt.date, dt.date] | None:
    stamp = cfg.get("progress", {}).get("agent_token_set")
    if not stamp:
        return None
    made = dt.date.fromisoformat(stamp)
    return made, made + dt.timedelta(days=int(cfg["token_days"]))


def step_agent_token(ctx: Ctx, cfg: dict, force: bool = False):
    age = token_age(cfg)
    if age and not force:
        made, expires = age
        left = (expires - dt.date.today()).days
        if left > 14:
            return "already", f"set on {made}, expires about {expires} ({left} days left)"
        console.print(f"  [yellow]The agent token expires about {expires}.[/] Replacing it now.")
    url = agent_token_url(cfg)
    note(f"The agent gets its own GitHub token, limited to [bold]{cfg['repo']}[/].\n\n"
         "1. A page opens with the name, expiry and permissions filled in.\n"
         "2. Under [bold]Repository access[/] choose [bold]Only select repositories[/]\n"
         f"   and pick [bold]{cfg['repo']}[/]. This is the one thing the link cannot fill in.\n"
         "3. Check the permissions read: Contents, Issues and Pull requests = Read and write.\n"
         "   Leave Administration, Workflows and Secrets off.\n"
         "4. Generate the token and copy it.\n"
         "5. Come back here. sbx will ask you to paste it. The token is held on this computer\n"
         "   by sbx and is never written into the sandbox or into this repo.")
    command = [ctx.sbx, "secret", "set", "github", "--sandbox", cfg["name"]]
    if ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would open {url}")
        console.print(f"  [yellow]dry-run[/] would run: {show_cmd(command)}")
        return "dry-run", "token page, then sbx asks for the token"
    if ctx.yes:
        return "pending", f"run: sbx secret set github --sandbox {cfg['name']}"
    if not ask_confirm(ctx, "Create the token now?", True):
        return "pending", f"run later: uv run agentsetup.py rotate {cfg['name']}"
    open_url(ctx, url)
    questionary.press_any_key_to_continue("Press any key once you have copied the token...").ask()
    sh(ctx, command, mutate=True, interactive=True)
    mark(ctx, cfg, "agent_token_set", dt.date.today().isoformat())
    expires = dt.date.today() + dt.timedelta(days=int(cfg["token_days"]))
    return "done", f"stored for sandbox {cfg['name']}; expires about {expires}"


def step_network(ctx: Ctx, cfg: dict):
    hosts = cfg.get("network_allow") or []
    if not hosts:
        return "skipped", "no extra hosts in the project file"
    if cfg.get("progress", {}).get("network_allow") == hosts:
        return "already", ", ".join(hosts)
    sh(ctx, [ctx.sbx, "policy", "allow", "network", "--sandbox", cfg["name"], ",".join(hosts)], mutate=True)
    if ctx.dry_run:
        return "dry-run", ", ".join(hosts)
    mark(ctx, cfg, "network_allow", hosts)
    return "done", ", ".join(hosts)


def step_clone(ctx: Ctx, cfg: dict):
    repo_dir = cfg["repo"].split("/", 1)[1]
    if cfg.get("progress", {}).get("cloned"):
        return "already", f"{cfg['workspace_dir']}/{repo_dir}"
    if not cfg.get("progress", {}).get("agent_token_set") and not ctx.dry_run:
        return "pending", "set the agent token first, then re-run"
    script = "\n".join([
        "set -e",
        f"mkdir -p {shlex.quote(cfg['workspace_dir'])}",
        f"cd {shlex.quote(cfg['workspace_dir'])}",
        f"if [ ! -d {shlex.quote(repo_dir)}/.git ]; then gh repo clone {shlex.quote(cfg['repo'])}; fi",
        f"cd {shlex.quote(repo_dir)}",
        f"git config --global user.name {shlex.quote(cfg['agent_name'])}",
        f"git config --global user.email {shlex.quote(cfg['agent_email'])}",
        "git config --global init.defaultBranch main",
        "gh auth setup-git >/dev/null 2>&1 || true",
        "git ls-remote --heads origin >/dev/null",
        "echo agentsetup-clone-ok",
    ])
    try:
        cp = sh(ctx, [ctx.sbx, "exec", cfg["name"], "bash", "-lc", script], mutate=True,
                display=f"sbx exec {cfg['name']} bash -lc '<clone {cfg['repo']}, set git identity, test access>'")
    except StepError as exc:
        raise StepError(f"{exc}\nIf this is an access error, the sandbox may not have a working token. "
                        f"Run: uv run agentsetup.py rotate {cfg['name']}") from exc
    if ctx.dry_run:
        return "dry-run", f"{cfg['workspace_dir']}/{repo_dir}"
    if "agentsetup-clone-ok" not in cp.stdout:
        raise StepError("The clone ran but the final access check did not report success.\n" + cp.stdout[-800:])
    mark(ctx, cfg, "cloned")
    return "done", f"{cfg['workspace_dir']}/{repo_dir}, commits as {cfg['agent_name']}"


def step_ssh(ctx: Ctx, cfg: dict):
    sh(ctx, [ctx.sbx, "setup", "ssh"], mutate=True)
    return ("dry-run" if ctx.dry_run else "done"), f"{cfg['name']}.sbx is now an SSH host on this computer"


def manual_step(ctx: Ctx, cfg: dict, key: str, text: str, pending: str):
    if cfg.get("progress", {}).get(key):
        return "already", "confirmed on an earlier run"
    note(text)
    if ask_done(ctx):
        mark(ctx, cfg, key)
        return "done", ""
    return "pending", pending


def cmd_project(ctx: Ctx, repo_arg: str | None) -> None:
    preflight(ctx)
    board = load_board()
    if not board:
        console.print("\n[yellow]No board yet.[/] The board is created once and shared by every project.")
        if ctx.dry_run:
            board = {"owner": ctx.login, "user_id": ctx.user_id, "number": 0, "id": "", "url": "",
                     "title": BOARD_TITLE}
        elif ask_confirm(ctx, "Create the board now?", True):
            cmd_board(ctx)
            board = load_board()
        if not board:
            raise StepError("Run `uv run agentsetup.py board` first.")
    cfg = choose_project(ctx, repo_arg)
    report, state = Report(), {}
    name, repo = cfg["name"], cfg["repo"]
    repo_dir = repo.split("/", 1)[1]

    # GitHub side: works on any computer.
    run_step(ctx, report, f"Repository {repo}", lambda: step_repo_access(ctx, cfg, state))
    if "repo" not in state:
        report.show(f"Project {name}")
        raise StepError("Cannot continue without access to the repository.")
    run_step(ctx, report, "Labels", lambda: step_labels(ctx, cfg))
    run_step(ctx, report, "Default-branch protection", lambda: step_ruleset(ctx, cfg))
    if board["id"]:
        run_step(ctx, report, "Link repo to the board", lambda: step_link_board(ctx, cfg, state, board))
    run_step(ctx, report, "Label-sync workflow and templates (pull request)",
             lambda: step_repo_files(ctx, cfg, state, board))
    run_step(ctx, report, "Board token for the workflow", lambda: step_board_secret(ctx, cfg))
    if board["id"]:
        run_step(ctx, report, "Existing issues", lambda: step_existing_issues(ctx, cfg, board))

    # Sandbox side: only where sbx is installed.
    if not ctx.sbx:
        report.add("Sandbox steps", "pending", "run this command again on the computer that has sbx")
        report.show(f"Project {name}")
        return
    run_step(ctx, report, "Create the sandbox", lambda: step_sandbox_create(ctx, cfg))
    run_step(ctx, report, "Agent token", lambda: step_agent_token(ctx, cfg))
    run_step(ctx, report, "Extra network access", lambda: step_network(ctx, cfg))
    run_step(ctx, report, "Clone the repo inside the sandbox", lambda: step_clone(ctx, cfg))
    run_step(ctx, report, "SSH access to the sandbox", lambda: step_ssh(ctx, cfg))

    # Steps only a person can do.
    run_step(ctx, report, "Sign Claude in (by hand)", lambda: manual_step(
        ctx, cfg, "claude_login",
        "In a second terminal on this computer:\n\n"
        f"1. Run   [bold]sbx run {name}[/]\n"
        "2. The first sandbox start may ask for a network preset. Choose [bold]Balanced[/].\n"
        "3. When Claude Code starts, type [bold]/login[/] and finish signing in in your browser.\n"
        "4. Type [bold]/exit[/]. The sandbox keeps running.",
        f"sbx run {name}, then /login"))
    run_step(ctx, report, "Check SSH (by hand)", lambda: manual_step(
        ctx, cfg, "ssh_checked",
        "In a second terminal on this computer:\n\n"
        f"1. Run   [bold]ssh {name}.sbx[/]\n"
        "2. You should land in a shell inside the sandbox. Type [bold]exit[/] to leave.\n\n"
        "If ssh is not found, install the Windows OpenSSH client and re-run this step.",
        f"ssh {name}.sbx"))
    run_step(ctx, report, "Add the sandbox to Orca (by hand)", lambda: manual_step(
        ctx, cfg, "orca_target",
        "In Orca on this computer:\n\n"
        "1. Settings -> SSH -> Add Target\n"
        f"2. Host [bold]{name}.sbx[/]   Username [bold]_default_user_[/]\n"
        "   Leave the port and identity file as they are.\n"
        "3. Test, then Save. The first connection is slow while Orca installs its helper.\n"
        "   If it stalls, open the sbx dashboard (run sbx) and approve any blocked request.",
        f"Orca: add SSH target {name}.sbx"))
    run_step(ctx, report, "First workspace and smoke test (by hand)", lambda: manual_step(
        ctx, cfg, "smoke_test",
        "In Orca on this computer:\n\n"
        f"1. Create a workspace and set Run on to [bold]{name}.sbx[/].\n"
        f"2. Choose Set project location and browse to [bold]{cfg['workspace_dir']}/{repo_dir}[/].\n"
        "3. Start a Claude agent and ask:\n"
        '   "Summarise this repository\'s README. Do not change anything."\n'
        "4. Confirm it answers from the real files.",
        "create an Orca workspace on the sandbox and run the smoke test"))
    run_step(ctx, report, "Remote check from your other computer (by hand)", lambda: manual_step(
        ctx, cfg, "remote_checked",
        "This is the one part of the design that has not been proven yet.\n\n"
        "1. On this computer, in Orca: Settings -> Remote Orca Servers -> Share,\n"
        "   choose Another device, pick the Tailscale address, Create link.\n"
        "2. On your other computer, in Orca: Settings -> Remote Orca Servers -> Add Server,\n"
        "   paste the link.\n"
        f"3. From there, create a workspace that runs on [bold]{name}.sbx[/] and send it a message.\n\n"
        "If the sandbox is not offered as a place to run, answer No here and tell Claude:\n"
        "the remote-access layer needs a different approach, but nothing above is wasted.",
        "test driving the sandbox from your other computer"))
    report.show(f"Project {name}")
    console.print(f"\nSaved in projects/{name}.toml. Re-run this command any time; finished steps are skipped.")


# =============================================================================
# Rotate and status
# =============================================================================

def cmd_rotate(ctx: Ctx, target: str | None) -> None:
    preflight(ctx)
    cfg = choose_project(ctx, target, allow_new=False)
    report = Report()
    which = ask_select(ctx, "Which token?", ["Agent token (sandbox)", f"Board token ({BOARD_SECRET})", "Both"],
                       "Agent token (sandbox)")
    if which != f"Board token ({BOARD_SECRET})":
        if ctx.sbx:
            run_step(ctx, report, "Agent token", lambda: step_agent_token(ctx, cfg, force=True))
        else:
            report.add("Agent token", "pending", "run this on the computer that has sbx")
    if which != "Agent token (sandbox)":
        def replace_board_token():
            url = "https://github.com/settings/tokens/new?" + urlencode(
                {"scopes": "project,repo", "description": "agentsetup board sync"})
            note("Create a new classic token with the project and repo scopes, copy it,\n"
                 "then paste it when gh asks. Delete the old token on the same page afterwards.")
            command = [ctx.gh, "secret", "set", BOARD_SECRET, "--repo", cfg["repo"]]
            if ctx.dry_run or ctx.yes:
                console.print(f"  would open {url}\n  would run: {show_cmd(command)}")
                return ("dry-run" if ctx.dry_run else "pending"), "token page, then gh asks for the token"
            open_url(ctx, url)
            questionary.press_any_key_to_continue("Press any key once you have copied the token...").ask()
            sh(ctx, command, mutate=True, interactive=True)
            mark(ctx, cfg, "board_token_set", dt.date.today().isoformat())
            return "done", f"{BOARD_SECRET} replaced on {cfg['repo']}"
        run_step(ctx, report, "Board token", replace_board_token)
    report.show(f"Tokens for {cfg['name']}")


def cmd_status(ctx: Ctx) -> None:
    preflight(ctx, grant=False)
    board = load_board()
    heading("Board")
    if board:
        console.print(f"  {board['title']}: {board['url']}")
    else:
        console.print("  Not created yet. Run: uv run agentsetup.py board")
    heading("Projects")
    projects = list_projects()
    if not projects:
        console.print("  None yet. Run: uv run agentsetup.py project")
        return
    sandboxes = sandbox_names(ctx) if ctx.sbx else set()
    table = Table()
    for col in ("Project", "Repository", "Sandbox", "Agent token", "By-hand steps left"):
        table.add_column(col)
    manual = ["claude_login", "ssh_checked", "orca_target", "smoke_test", "remote_checked"]
    for cfg in projects:
        progress = cfg.get("progress", {})
        age = token_age(cfg)
        token = f"expires about {age[1]}" if age else "not set"
        box = "exists" if cfg["name"] in sandboxes else ("unknown here" if not ctx.sbx else "missing")
        left = [m for m in manual if not progress.get(m)]
        table.add_row(cfg["name"], cfg["repo"], box, token, ", ".join(left) or "none")
    console.print(table)


# =============================================================================
# Entry point
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        prog="agentsetup.py",
        description="Wizard that prepares GitHub and a Docker sandbox for an AI-agent project.")
    parser.add_argument("command", nargs="?", choices=["board", "project", "rotate", "status"],
                        help="omit to get a menu")
    parser.add_argument("target", nargs="?", help="owner/repo or a saved project name")
    parser.add_argument("--dry-run", action="store_true", help="show every change without making it")
    parser.add_argument("--yes", action="store_true",
                        help="accept defaults without asking (by-hand steps stay pending)")
    args = parser.parse_args()
    ctx = Ctx(dry_run=args.dry_run, yes=args.yes)

    if ctx.dry_run:
        console.print(Panel("Dry run: nothing will be created or changed.", border_style="yellow", expand=False))
    command = args.command
    try:
        if not command:
            options = {
                "Set up or update the board (one-time)": "board",
                "Set up or continue a project": "project",
                "Replace a project's tokens": "rotate",
                "Show status": "status",
            }
            command = options[ask_select(ctx, "What would you like to do?", list(options),
                                         "Show status" if ctx.yes else None)]
        if command == "board":
            cmd_board(ctx)
        elif command == "project":
            cmd_project(ctx, args.target)
        elif command == "rotate":
            cmd_rotate(ctx, args.target)
        else:
            cmd_status(ctx)
    except Abort:
        console.print("\nStopped. Nothing is lost: re-run to pick up where you left off.")
        return 130
    except StepError as exc:
        console.print(f"\n[red]Stopped:[/] {escape(str(exc))}")
        return 1
    except KeyboardInterrupt:
        console.print("\nStopped.")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
