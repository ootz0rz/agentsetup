# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "rich>=13.7",
#     "questionary>=2.0",
#     "tomli-w>=1.0",
# ]
# ///
"""agentsetup: a wizard that prepares GitHub repos and a Docker sandbox for an AI-agent project.

    uv run agentsetup.py             menu
    uv run agentsetup.py machine     once per computer that hosts sandboxes
    uv run agentsetup.py project     per project: repos, sandbox, guided by-hand steps
    uv run agentsetup.py rotate      replace a project's GitHub token
    uv run agentsetup.py status      check tools and list projects

Add --dry-run to any command to see every change without making it.

Tasks live in Linear and agents are run from Orca. The wizard touches neither:
it guides you through the few steps in each that only a person can do.

The wizard never reads or stores a token. The agent's token is pasted straight
into the prompt of `sbx`, which keeps it in its own secret store.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import platform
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
# CONFIG: defaults and names. Edit here.
# =============================================================================

# How the working agreement refers to the person who assigns and reviews work.
OWNER_NAME = "H"

DEFAULTS = {
    "agent": "claude",
    "cpus": 8,
    "memory": "16g",
    "token_days": 90,
    "agent_email": "agent@sandbox.local",
    "workspace_dir": "/home/agent/workspace",
}

# What the agent's GitHub token may do. Nothing else is granted: no Issues
# (tasks live in Linear), no Administration (settings, rulesets, deleting the
# repo), no Workflows, no Secrets.
AGENT_TOKEN_PERMISSIONS = {"contents": "write", "pull_requests": "write"}

# Sandboxes without host folders need at least this version of sbx.
MIN_SBX_VERSION = (0, 42, 0)

# Two rulesets per repo. Nobody is exempt from either, the owner included: an agent works
# under the owner's account, so an exemption for the owner would exempt the agent.
RULESETS = {
    "branch": {
        "name": "agentsetup: protect default branch",
        "target": "branch",
        "include": ["~DEFAULT_BRANCH"],
        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}],
        "already": "default branch cannot be deleted or force-pushed",
        "done": "default branch protected from deletion and force-push",
    },
    # Creating a tag stays allowed, or the owner could not tag a release either.
    "tag": {
        "name": "agentsetup: protect tags",
        "target": "tag",
        "include": ["~ALL"],
        "rules": [{"type": "deletion"}, {"type": "update"}],
        "already": "existing tags cannot be moved or deleted",
        "done": "existing tags can no longer be moved or deleted. This binds you too: "
                "to move or delete one, switch the ruleset off in the repo's settings first",
    },
}
BOOTSTRAP_BRANCH_PREFIX = "agentsetup/bootstrap-"

# Files the wizard adds to each repo, through a pull request.
PR_TEMPLATE_PATH = ".github/pull_request_template.md"
AGENTS_PATH = "AGENTS.md"
CLAUDE_PATH = "CLAUDE.md"

# Markers. Text between a start and an end marker belongs to the wizard and is
# replaced on a re-run. Everything outside them is left alone.
PR_TEMPLATE_MARK = "<!-- agentsetup:pull-request-template -->"
AGREEMENT_START = "<!-- agentsetup:working-agreement:start -->"
AGREEMENT_END = "<!-- agentsetup:working-agreement:end -->"
POINTER_START = "<!-- agentsetup:agents-pointer:start -->"
POINTER_END = "<!-- agentsetup:agents-pointer:end -->"

# Claude Code reads CLAUDE.md, not AGENTS.md. The bare @AGENTS.md line is what
# makes it load the file, so it must stay outside backticks.
POINTER_BLOCK = "\n".join([
    POINTER_START,
    "The rules for working in this repository are in [AGENTS.md](AGENTS.md).",
    "The line below loads that file for Claude Code, which does not read it otherwise.",
    "",
    "@AGENTS.md",
    POINTER_END,
])

# =============================================================================
# Plumbing
# =============================================================================

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
PROJECTS = ROOT / "projects"
MACHINES = ROOT / "machines"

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
         mutate: bool = False, missing_ok: bool = False):
    """Call the GitHub REST API through gh. Returns parsed JSON, or None for a
    404 when missing_ok is set, or None in dry-run for a mutating call."""
    cmd = [ctx.gh, "api", "--method", method, path]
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


def read_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def write_toml(path: Path, data: dict) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(tomli_w.dumps(data).encode("utf-8"))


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
    ctx.login = json.loads(body)["login"]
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
                      "    gh auth refresh -h github.com -s repo")
        return
    if "repo" in ctx.scopes:
        return
    console.print("  gh is missing the [yellow]repo[/] permission, which the wizard needs to add\n"
                  "  rulesets and open pull requests.")
    if ctx.dry_run or not grant:
        console.print("  To grant it: gh auth refresh -h github.com -s repo")
        return
    if ask_confirm(ctx, "Grant it now? (gh opens your browser)", True):
        sh(ctx, [ctx.gh, "auth", "refresh", "-h", "github.com", "-s", "repo"],
           mutate=True, interactive=True)
        ctx.scopes.add("repo")


# =============================================================================
# Machine (once per computer that hosts sandboxes)
# =============================================================================

def machine_name() -> str:
    raw = (platform.node() or "this-computer").split(".")[0].lower()
    return re.sub(r"[^a-z0-9-]+", "-", raw).strip("-") or "this-computer"


def machine_file() -> Path:
    return MACHINES / f"{machine_name()}.toml"


def load_machine() -> dict:
    path = machine_file()
    return read_toml(path) if path.exists() else {"host": machine_name()}


def save_machine(ctx: Ctx, machine: dict) -> None:
    if not ctx.dry_run:
        write_toml(machine_file(), machine)


def step_sbx_version(ctx: Ctx, machine: dict):
    cp = sh(ctx, [ctx.sbx, "version"], check=False)
    text = (cp.stdout or cp.stderr or "").strip()
    found = re.search(r"(\d+)\.(\d+)\.(\d+)", text)
    if not found:
        return "done", "could not read the version; carrying on"
    version = tuple(int(part) for part in found.groups())
    shown = ".".join(str(part) for part in version)
    if version < MIN_SBX_VERSION:
        wanted = ".".join(str(part) for part in MIN_SBX_VERSION)
        raise StepError(f"sbx {shown} is installed. Sandboxes without host folders need {wanted} or later.\n"
                        "Update sbx, then re-run.")
    machine["sbx_version"] = shown
    save_machine(ctx, machine)
    return "done", f"sbx {shown}"


def step_global_github_secret(ctx: Ctx):
    """Read-only. sbx gives a sandbox the global GitHub secret when it has none of its own."""
    cp = sh(ctx, [ctx.sbx, "secret", "ls"], check=False)
    by_hand = "run `sbx secret ls` and check there is no (global) github line"
    if cp.returncode != 0:
        return "pending", f"could not list sbx's secrets; {by_hand}"
    lines = [line.lower() for line in cp.stdout.splitlines()]
    if any("github" in line and "global" in line for line in lines):
        note("sbx holds a [bold]global[/] GitHub secret on this computer.\n\n"
             "A sandbox that has no GitHub token of its own uses the global one, so an agent\n"
             "could reach every repository that token can. A project's own token takes\n"
             "precedence once it is set, but a new or rebuilt sandbox is uncovered until then.\n\n"
             "To remove it:   [bold]sbx secret rm github[/]\n"
             "The wizard does not remove it for you.")
        return "pending", "a global GitHub secret exists; remove it with: sbx secret rm github"
    return "done", "no global GitHub secret; a sandbox can use only its own token"


def step_ssh_setup(ctx: Ctx, machine: dict):
    if machine.get("ssh_setup"):
        return "already", f"set up on {machine['ssh_setup']}"
    sh(ctx, [ctx.sbx, "setup", "ssh"], mutate=True, interactive=True)
    if ctx.dry_run:
        return "dry-run", "each sandbox becomes an SSH host named NAME.sbx on this computer"
    machine["ssh_setup"] = dt.date.today().isoformat()
    save_machine(ctx, machine)
    return "done", "each sandbox is now an SSH host named NAME.sbx on this computer"


def machine_manual(ctx: Ctx, machine: dict, key: str, text: str, pending: str):
    if machine.get(key):
        return "already", "confirmed on an earlier run"
    note(text)
    if ask_done(ctx):
        machine[key] = True
        save_machine(ctx, machine)
        return "done", ""
    return "pending", pending


def cmd_machine(ctx: Ctx) -> None:
    preflight(ctx)
    if not ctx.sbx:
        raise StepError("`machine` is for the computer that hosts the sandboxes, and sbx was not found here.")
    machine, report = load_machine(), Report()
    run_step(ctx, report, "sbx version", lambda: step_sbx_version(ctx, machine))
    run_step(ctx, report, "No global GitHub secret", lambda: step_global_github_secret(ctx))
    run_step(ctx, report, "SSH access to sandboxes", lambda: step_ssh_setup(ctx, machine))
    run_step(ctx, report, "Pair your other computer's Orca with this one (by hand)", lambda: machine_manual(
        ctx, machine, "orca_paired",
        "This lets Orca on your laptop and phone drive the sandboxes on this computer.\n\n"
        "1. On this computer, in Orca: Settings -> Remote Orca Servers -> Share,\n"
        "   choose Another device, pick the Tailscale address, Create link.\n"
        "2. On your other computer, in Orca: Settings -> Remote Orca Servers -> Add Server,\n"
        "   paste the link.\n"
        "3. On your phone, pair Orca Mobile with this computer the same way.\n\n"
        "Whether a sandbox can then be driven from the other computer is checked per\n"
        "project, in that project's end-to-end check.",
        "pair Orca on your other devices with this computer"))
    report.show(f"Machine {machine['host']}")
    console.print("\n  Sandbox disks stay in sbx's default location. Moving them is not handled yet.")
    if ctx.dry_run:
        console.print("  Dry run: nothing was changed or saved.")
    else:
        console.print(f"  Saved in machines/{machine_file().name}. Next: [bold]uv run agentsetup.py project[/]")


# =============================================================================
# Project (a sandbox and one or more repos)
# =============================================================================

# sbx allows 2 to 63 letters, numbers, hyphens and periods. The wizard leaves out
# periods, because the sandbox is reached as NAME.sbx.
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,61}[A-Za-z0-9]$")
NAME_HELP = "2 to 63 letters, numbers and hyphens, starting and ending with a letter or number"
RESERVED_NAMES = {"default", "con", "prn", "aux", "nul",
                  *(f"com{n}" for n in range(1, 10)), *(f"lpt{n}" for n in range(1, 10))}
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
MEMORY_RE = re.compile(r"^[0-9]+[mg]$")


def project_file(name: str) -> Path:
    return PROJECTS / f"{name}.toml"


def normalize_project(cfg: dict) -> dict:
    """Accept project files written by the first version, which had one `repo`."""
    if "repos" not in cfg and "repo" in cfg:
        cfg["repos"] = [cfg.pop("repo")]
    cfg.setdefault("repos", [])
    cfg.setdefault("linear_project", "")
    cfg.setdefault("network_allow", [])
    progress = cfg.setdefault("progress", {})
    if progress.get("cloned") is True:        # first version stored a flag
        progress["cloned"] = list(cfg["repos"])
    return cfg


def list_projects() -> list[dict]:
    if not PROJECTS.exists():
        return []
    return [normalize_project(read_toml(path)) for path in sorted(PROJECTS.glob("*.toml"))]


def save_project(ctx: Ctx, cfg: dict) -> None:
    if not ctx.dry_run:
        write_toml(project_file(cfg["name"]), cfg)


def mark(ctx: Ctx, cfg: dict, key: str, value=True) -> None:
    cfg.setdefault("progress", {})[key] = value
    save_project(ctx, cfg)


def parse_repos(text: str) -> list[str]:
    repos = []
    for part in re.split(r"[,\s]+", text.strip()):
        if part and part not in repos:
            repos.append(part)
    return repos


def check_repos(repos: list[str]) -> str | None:
    """Return a message if the list cannot be used, else None."""
    if not repos:
        return "Give at least one repository in the form owner/name"
    for repo in repos:
        if not REPO_RE.match(repo):
            return f'"{repo}" is not in the form owner/name'
    owners = {repo.split("/", 1)[0].lower() for repo in repos}
    if len(owners) > 1:
        return "All of a project's repos must have the same owner: one token cannot span owners"
    return None


def check_name(name: str) -> str | None:
    """Return a message if the name cannot be used for a sandbox, else None."""
    if not NAME_RE.match(name):
        return NAME_HELP
    if name.lower() in RESERVED_NAMES:
        return f'"{name}" is a reserved name. Pick another'
    return None


def describe(cfg: dict) -> str:
    return f"{cfg['name']}  ({', '.join(cfg['repos'])})"


def choose_project(ctx: Ctx, target: str | None, allow_new: bool = True) -> dict:
    existing = list_projects()
    if target:
        for cfg in existing:
            if target == cfg["name"] or target in cfg["repos"]:
                return cfg
    if not allow_new:
        if not existing or target:
            raise StepError("No saved project matches. Run `uv run agentsetup.py status` to list them.")
        choices = [describe(c) for c in existing]
        return existing[choices.index(ask_select(ctx, "Which project?", choices))]
    if target:
        if not REPO_RE.match(target):
            raise StepError(f'"{target}" is not a saved project or an owner/repo name.')
        return new_project(ctx, target)
    if existing and not ctx.yes:
        choices = [describe(c) for c in existing] + ["Set up a new project"]
        picked = ask_select(ctx, "Which project?", choices)
        if picked != choices[-1]:
            return existing[choices.index(picked)]
    return new_project(ctx, None)


def new_project(ctx: Ctx, first_repo: str | None) -> dict:
    if ctx.yes and not first_repo:
        raise StepError("With --yes, name the repository for a new project:\n"
                        "  uv run agentsetup.py --yes project owner/repo")
    heading("New project")
    console.print("  A project is one sandbox and one or more repos.\n"
                  "  These answers are saved in projects/ so a re-run or a rebuild asks nothing.")
    answer = ask_text(ctx, "GitHub repositories (owner/name, comma separated if several):",
                      first_repo or f"{ctx.login}/",
                      validate=lambda v: check_repos(parse_repos(v)) or True)
    repos = parse_repos(answer)
    problem = check_repos(repos)
    if problem:
        raise StepError(problem)
    short = re.sub(r"[^A-Za-z0-9]+", "-", repos[0].split("/", 1)[1]).strip("-")[:63].strip("-")
    name = ask_text(ctx, "Project name (also the sandbox's name):", short,
                    validate=lambda v: check_name(v.strip()) or True)
    problem = check_name(name)
    if problem:
        raise StepError(f"Project name: {problem}.")
    if project_file(name).exists():
        raise StepError(f"A project named {name} already exists. Pick it from the list, or use another name.")
    linear = ask_text(ctx, "Link to the project in Linear (blank to add later):", "",
                      validate=lambda v: (not v.strip() or v.strip().startswith("https://linear.app/"))
                      or "A link that starts with https://linear.app/, or blank")
    cpus = ask_text(ctx, "CPU cores for the sandbox:", str(DEFAULTS["cpus"]),
                    validate=lambda v: v.strip().isdigit() or "A whole number")
    memory = ask_text(ctx, "Memory for the sandbox (for example 16g):", DEFAULTS["memory"],
                      validate=lambda v: bool(MEMORY_RE.match(v.strip())) or "Like 8g or 16g")
    agent_name = ask_text(ctx, "Name the agent's commits are made under:", f"{name}-agent")
    allow = ask_text(ctx, "Extra hosts the sandbox may reach (comma separated, blank for none):", "")
    cfg = {
        "name": name,
        "repos": repos,
        "linear_project": linear,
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
    return cfg          # saved by cmd_project once every repo has been reached


# ----- GitHub steps, once per repo -------------------------------------------

def step_repo_access(ctx: Ctx, repo: str, state: dict):
    info = rest(ctx, "GET", f"repos/{repo}", missing_ok=True)
    if info is None:
        raise StepError(f"GitHub does not show a repository named {repo} to this account.\n"
                        "Check the spelling, and that gh is signed in as an account that can see it.")
    if not (info.get("permissions") or {}).get("admin"):
        raise StepError(f"You need admin rights on {repo} to add a ruleset.")
    state[repo] = {"default_branch": info["default_branch"], "private": info["private"]}
    kind = "private" if info["private"] else "public"
    return "done", f"checked: {kind} repository, default branch {info['default_branch']}, you are an admin"


def step_ruleset(ctx: Ctx, repo: str, kind: str):
    spec = RULESETS[kind]
    for rs in rest(ctx, "GET", f"repos/{repo}/rulesets"):
        if rs.get("name") == spec["name"]:
            return "already", spec["already"]
    body = {
        "name": spec["name"],
        "target": spec["target"],
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {"ref_name": {"include": spec["include"], "exclude": []}},
        "rules": spec["rules"],
    }
    try:
        rest(ctx, "POST", f"repos/{repo}/rulesets", body, mutate=True)
    except StepError as exc:
        raise StepError(f"{exc}\nRulesets on private repositories need GitHub Pro. "
                        "If the account is on Pro, check that gh is signed in as the repo owner.") from exc
    return ("dry-run" if ctx.dry_run else "done"), spec["done"]


def template(name: str) -> str:
    text = (TEMPLATES / name).read_text(encoding="utf-8").replace("\r\n", "\n")
    return text.replace("__OWNER__", OWNER_NAME)


def agreement_section() -> str:
    return f"{AGREEMENT_START}\n{template('working-agreement.md').strip()}\n{AGREEMENT_END}"


def replace_block(text: str, start: str, end: str, block: str) -> str | None:
    """Replace the text from `start` to `end`, markers included. None if absent."""
    first, last = text.find(start), text.find(end)
    if first == -1 or last == -1 or last < first:
        return None
    return text[:first] + block + text[last + len(end):]


def wanted_agents(current: str | None) -> str:
    section = agreement_section()
    if current is None:
        return ("# AGENTS.md\n\nGuidance for AI agents working in this repository.\n\n"
                f"{section}\n")
    replaced = replace_block(current, AGREEMENT_START, AGREEMENT_END, section)
    if replaced is not None:
        return replaced
    return current.rstrip("\n") + f"\n\n{section}\n"


def wanted_claude(current: str | None) -> str:
    if current is None:
        return f"# CLAUDE.md\n\n{POINTER_BLOCK}\n"
    replaced = replace_block(current, POINTER_START, POINTER_END, POINTER_BLOCK)
    if replaced is not None:
        return replaced
    if re.search(r"(?m)^@AGENTS\.md[ \t]*$", current):
        return current                      # already imports it its own way
    lines = current.split("\n")
    if lines and lines[0].startswith("# "):
        rest_of_file = "\n".join(lines[1:]).lstrip("\n")
        return f"{lines[0]}\n\n{POINTER_BLOCK}\n\n{rest_of_file}"
    return f"{POINTER_BLOCK}\n\n{current}"


def wanted_pr_template(current: str | None) -> str | None:
    """None means: the repo has its own template, leave it alone."""
    ours = template("pull_request_template.md")
    if current is None or PR_TEMPLATE_MARK in current:
        return ours
    return None


@dataclass
class RepoFile:
    sha: str
    text: str          # with \n line endings
    crlf: bool         # the file on GitHub uses \r\n


def get_file(ctx: Ctx, repo: str, path: str, ref: str) -> RepoFile | None:
    info = rest(ctx, "GET", f"repos/{repo}/contents/{path}?ref={ref}", missing_ok=True)
    if not info or isinstance(info, list):
        return None
    raw = base64.b64decode(info.get("content") or "").decode("utf-8", errors="replace")
    return RepoFile(info["sha"], raw.replace("\r\n", "\n"), "\r\n" in raw)


def repo_file_changes(ctx: Ctx, repo: str, base: str) -> tuple[dict[str, tuple[str, RepoFile | None]], list[str]]:
    """Return ({path: (new text, current file)}, notes)."""
    changes, notes = {}, []
    builders = [(PR_TEMPLATE_PATH, wanted_pr_template), (AGENTS_PATH, wanted_agents),
                (CLAUDE_PATH, wanted_claude)]
    for path, build in builders:
        current = get_file(ctx, repo, path, base)
        wanted = build(current.text if current else None)
        if wanted is None:
            notes.append(f"{path} is the repo's own and was left alone")
        elif current is None or wanted != current.text:
            changes[path] = (wanted, current)
    return changes, notes


def step_repo_files(ctx: Ctx, repo: str, state: dict):
    base = state[repo]["default_branch"]
    changes, notes = repo_file_changes(ctx, repo, base)
    for line in notes:
        console.print(f"  {escape(line)}")
    if not changes:
        return "already", "working agreement and pull request template are on the default branch"

    prs = json.loads(sh(ctx, [ctx.gh, "pr", "list", "--repo", repo, "--state", "open",
                              "--json", "url,headRefName"]).stdout or "[]")
    for pr in prs:
        if pr["headRefName"].startswith(BOOTSTRAP_BRANCH_PREFIX):
            console.print(f"  An earlier pull request from this wizard is still open: {pr['url']}")
            if ask_done(ctx, "Have you merged it?"):
                return "done", "merged; re-run later to confirm nothing else changed"
            return "pending", f"review and merge {pr['url']}"

    branch = BOOTSTRAP_BRANCH_PREFIX + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    listing = ", ".join(f"{path} ({'update' if current else 'new'})" for path, (_, current) in changes.items())
    console.print(f"  Files: {escape(listing)}")
    if ctx.dry_run:
        console.print(f"  [yellow]dry-run[/] would push them to a new branch {branch} and open a pull request")
        return "dry-run", f"{len(changes)} files in a pull request"
    sha = rest(ctx, "GET", f"repos/{repo}/git/ref/heads/{base}")["object"]["sha"]
    rest(ctx, "POST", f"repos/{repo}/git/refs", {"ref": f"refs/heads/{branch}", "sha": sha}, mutate=True)
    for path, (text, current) in changes.items():
        if current and current.crlf:
            text = text.replace("\n", "\r\n")        # keep the file's own line endings
        body = {"message": f"agentsetup: {'update' if current else 'add'} {path}", "branch": branch,
                "content": base64.b64encode(text.encode("utf-8")).decode("ascii")}
        if current:
            body["sha"] = current.sha
        rest(ctx, "PUT", f"repos/{repo}/contents/{path}", body, mutate=True)
    lines = {
        PR_TEMPLATE_PATH: "is the pull request template agents fill in.",
        AGENTS_PATH: "holds the working agreement: how an agent takes a task, opens a draft "
                     "pull request, asks for review and reports follow-ups. Only the marked section is the wizard's.",
        CLAUDE_PATH: "points Claude Code at AGENTS.md. Claude Code does not read AGENTS.md by itself.",
    }
    pr_body = ("Added by the agentsetup wizard.\n\n"
               + "\n".join(f"- `{path}` {lines[path]}" for path in changes)
               + "\n\nNothing else in the repo is changed. Text outside the wizard's markers is left as it was.")
    cp = sh(ctx, [ctx.gh, "pr", "create", "--repo", repo, "--base", base, "--head", branch,
                  "--title", "agentsetup: working agreement and pull request template", "--body", pr_body],
            mutate=True, display=f"gh pr create --repo {repo} --base {base} --head {branch}")
    url = cp.stdout.strip().splitlines()[-1] if cp.stdout.strip() else "(see the repo's pull requests)"
    console.print(f"  Pull request: {url}")
    note("Read the pull request, then merge it yourself.\n"
         "Agents see the working agreement once it is on the default branch.")
    if ask_done(ctx, "Have you merged it?"):
        return "done", f"merged {url}"
    return "pending", f"review and merge {url}"


# ----- Sandbox steps ---------------------------------------------------------

# Progress that lives inside a sandbox and is lost when it is removed.
SANDBOX_STATE_KEYS = ["network_allow", "cloned", "claude_login", "ssh_checked", "orca_target", "e2e_check"]
MANUAL_KEYS = ["claude_login", "ssh_checked", "orca_target", "linear_ready", "e2e_check"]


def sandbox_names(ctx: Ctx) -> set[str]:
    cp = sh(ctx, [ctx.sbx, "ls", "-q"], check=False)
    return {line.strip() for line in cp.stdout.splitlines() if line.strip()}


def step_sandbox_create(ctx: Ctx, cfg: dict):
    if cfg["name"] in sandbox_names(ctx):
        return "already", f"sandbox {cfg['name']} exists"
    # Shown live: the first sandbox downloads an image, which can take minutes.
    sh(ctx, [ctx.sbx, "create", "--name", cfg["name"], "--cpus", str(cfg["cpus"]),
             "--memory", cfg["memory"], cfg["agent"]], mutate=True, interactive=True)
    if ctx.dry_run:
        return "dry-run", f"{cfg['name']}: {cfg['cpus']} cores, {cfg['memory']}, no host folders attached"
    # A new sandbox has nothing inside it yet, so forget what an earlier one had.
    progress = cfg.setdefault("progress", {})
    rebuilt = any([progress.pop(key, None) for key in SANDBOX_STATE_KEYS])  # list: pop every key
    save_project(ctx, cfg)
    extra = " This replaces an earlier sandbox, so the in-sandbox steps run again." if rebuilt else ""
    return "done", f"{cfg['name']}: {cfg['cpus']} cores, {cfg['memory']}, no host folders attached.{extra}"


def agent_token_url(cfg: dict) -> str:
    owner = cfg["repos"][0].split("/", 1)[0]
    params = {"name": f"agent-{cfg['name']}"[:40],
              "description": f"Agent token for project {cfg['name']}. Created with agentsetup.",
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
    problem = check_repos(cfg["repos"])
    if problem:
        raise StepError(problem)
    progress = cfg.get("progress", {})
    age = token_age(cfg)
    if age and not force:
        made, expires = age
        left = (expires - dt.date.today()).days
        covered = progress.get("agent_token_repos") or cfg["repos"]
        if sorted(covered) != sorted(cfg["repos"]):
            console.print("  [yellow]The project's repos have changed since the token was made.[/] Replacing it now.")
        elif left > 14:
            return "already", f"set on {made}, expires about {expires} ({left} days left)"
        else:
            console.print(f"  [yellow]The agent token expires about {expires}.[/] Replacing it now.")
    url = agent_token_url(cfg)
    replacing = bool(age)
    repos = "\n".join(f"     [bold]{repo}[/]" for repo in cfg["repos"])
    note("The agent gets its own GitHub token, limited to this project's repos.\n\n"
         "1. A page opens with the name, expiry and permissions filled in.\n"
         "2. Under [bold]Repository access[/] choose [bold]Only select repositories[/] and pick exactly:\n"
         f"{repos}\n"
         "   This is the one thing the link cannot fill in.\n"
         "3. Check the permissions read: Contents and Pull requests = Read and write.\n"
         "   Leave everything else off, including Issues, Administration, Workflows and Secrets.\n"
         "4. Generate the token and copy it.\n"
         "5. Come back here. sbx will ask you to paste it. The token is held on this computer\n"
         "   by sbx and is never written into the sandbox or into this repo."
         + ("\n6. If sbx asks whether to replace the token it already holds, answer yes." if replacing else ""))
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
    cfg.setdefault("progress", {})["agent_token_repos"] = list(cfg["repos"])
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
    progress = cfg.get("progress", {})
    cloned = list(progress.get("cloned") or [])
    todo = [repo for repo in cfg["repos"] if repo not in cloned]
    where = cfg["workspace_dir"]
    if not todo:
        return "already", ", ".join(f"{where}/{r.split('/', 1)[1]}" for r in cfg["repos"])
    if not progress.get("agent_token_set") and not ctx.dry_run:
        return "pending", "set the agent token first, then re-run"
    script = ["set -e", f"mkdir -p {shlex.quote(where)}",
              f"git config --global user.name {shlex.quote(cfg['agent_name'])}",
              f"git config --global user.email {shlex.quote(cfg['agent_email'])}",
              "git config --global init.defaultBranch main",
              "gh auth setup-git >/dev/null 2>&1 || true"]
    for repo in todo:
        folder = shlex.quote(repo.split("/", 1)[1])
        script += [f"cd {shlex.quote(where)}",
                   f"if [ ! -d {folder}/.git ]; then gh repo clone {shlex.quote(repo)} {folder}; fi",
                   f"git -C {folder} ls-remote --heads origin >/dev/null",
                   f"echo agentsetup-clone-ok {shlex.quote(repo)}"]
    try:
        # One line, so no newline has to survive the trip through the Windows command line.
        cp = sh(ctx, [ctx.sbx, "exec", cfg["name"], "--", "bash", "-lc", "; ".join(script)], mutate=True,
                display=f"sbx exec {cfg['name']} -- bash -lc '<clone {', '.join(todo)}; set git identity; test access>'")
    except StepError as exc:
        raise StepError(f"{exc}\nIf this is an access error, the sandbox may not have a working token, or the "
                        f"token may not cover every repo. Run: uv run agentsetup.py rotate {cfg['name']}") from exc
    if ctx.dry_run:
        return "dry-run", ", ".join(todo)
    ok = [repo for repo in todo if f"agentsetup-clone-ok {repo}" in cp.stdout]
    if ok:
        mark(ctx, cfg, "cloned", cloned + ok)
    if len(ok) != len(todo):
        missing = ", ".join(repo for repo in todo if repo not in ok)
        raise StepError(f"The clone ran but access was not confirmed for: {missing}\n" + cp.stdout[-800:])
    return "done", f"{', '.join(todo)} in {where}, commits as {cfg['agent_name']}"


def manual_step(ctx: Ctx, cfg: dict, key: str, text: str, pending: str):
    if cfg.get("progress", {}).get(key):
        return "already", "confirmed on an earlier run"
    note(text)
    if ask_done(ctx):
        mark(ctx, cfg, key)
        return "done", ""
    return "pending", pending


def cmd_project(ctx: Ctx, target: str | None) -> None:
    preflight(ctx)
    cfg = choose_project(ctx, target)
    problem = check_repos(cfg["repos"])
    if problem:
        raise StepError(f"projects/{cfg['name']}.toml: {problem}")
    report, state = Report(), {}
    name, repos, where = cfg["name"], cfg["repos"], cfg["workspace_dir"]
    folders = [f"{where}/{repo.split('/', 1)[1]}" for repo in repos]

    # GitHub side: works on any computer. Reach every repo before changing any.
    for repo in repos:
        run_step(ctx, report, f"Repository {repo}", lambda repo=repo: step_repo_access(ctx, repo, state))
    if len(state) != len(repos):
        report.show(f"Project {name}")
        raise StepError("Nothing was changed. Every repository in the project must be reachable first.")
    save_project(ctx, cfg)
    for repo in repos:
        run_step(ctx, report, f"{repo}: default-branch protection",
                 lambda repo=repo: step_ruleset(ctx, repo, "branch"))
        run_step(ctx, report, f"{repo}: tag protection", lambda repo=repo: step_ruleset(ctx, repo, "tag"))
        run_step(ctx, report, f"{repo}: working agreement and pull request template (pull request)",
                 lambda repo=repo: step_repo_files(ctx, repo, state))

    # Sandbox side: only where sbx is installed.
    if not ctx.sbx:
        report.add("Sandbox steps", "pending", "run this command again on the computer that has sbx")
        report.show(f"Project {name}")
        return
    machine = load_machine()
    run_step(ctx, report, "No global GitHub secret", lambda: step_global_github_secret(ctx))
    run_step(ctx, report, "Create the sandbox", lambda: step_sandbox_create(ctx, cfg))
    run_step(ctx, report, "Agent token", lambda: step_agent_token(ctx, cfg))
    run_step(ctx, report, "Extra network access", lambda: step_network(ctx, cfg))
    run_step(ctx, report, "Clone the repos inside the sandbox", lambda: step_clone(ctx, cfg))
    run_step(ctx, report, "SSH access to sandboxes", lambda: step_ssh_setup(ctx, machine))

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
        "If ssh is not found, install the Windows OpenSSH client and re-run this step.\n"
        f"If the name {name}.sbx is not recognised, run [bold]sbx setup ssh[/] and try again.",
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
    linear = cfg.get("linear_project") or f"(none recorded yet: add linear_project to projects/{name}.toml)"
    several = ("" if len(repos) == 1 else
               "4. This project has several repos. A feature that touches more than one is a parent\n"
               "   issue with one sub-issue per repo. Consider switching on the team's auto-close for\n"
               "   parent issues, so the parent is Done when its sub-issues are.\n")
    run_step(ctx, report, "Linear (by hand)", lambda: manual_step(
        ctx, cfg, "linear_ready",
        "Tasks for this project live in Linear. In Linear:\n\n"
        "1. Open the GitHub integration in Linear's settings and check that each of these\n"
        "   repos is connected:\n"
        + "\n".join(f"     [bold]{repo}[/]" for repo in repos) + "\n"
        "   Leave the sync of GitHub issues off. It would make a second copy of every task.\n"
        f"2. The project exists: {linear}\n"
        "3. In the team's settings, under Issues, the pull request rules read:\n"
        "     draft opened = In Progress, opened = In Review, merged = Done.\n"
        + several +
        "\nAgents hold no Linear key. An issue moves when its pull request does.",
        "check the repos, the project and the pull request rules in Linear"))
    run_step(ctx, report, "End-to-end check (by hand)", lambda: manual_step(
        ctx, cfg, "e2e_check",
        "This proves the whole loop once. Several parts of it have never been tried,\n"
        "so the point is to find out. If a step fails, answer No and note which one.\n\n"
        "1. In Linear, create a small test issue in this project and set it to [bold]Todo[/].\n"
        "2. In Orca, find that issue in the task list and create a workspace from it. Set Run on to\n"
        f"   [bold]{name}.sbx[/] and the project location to [bold]{folders[0]}[/].\n"
        "3. Ask the agent to make a trivial change, following AGENTS.md.\n"
        "   It should open a draft pull request. Linear should show [bold]In Progress[/].\n"
        "4. Ask it to finish. It should have a second agent review the change, write what that\n"
        "   found into the pull request, and mark it ready. Linear should show [bold]In Review[/].\n"
        "5. Look at the pull request, then tell the agent it is approved. It should merge it.\n"
        "   Linear should show [bold]Done[/].\n"
        "6. Start another task and tell the agent to ask you a question before doing anything.\n"
        "   Orca should show [bold]Needs You[/] for that workspace.\n"
        "7. Repeat steps 2 and 6 from your other computer, and check your phone gets the alert.",
        "run the end-to-end check"))
    report.show(f"Project {name}")
    if ctx.dry_run:
        console.print("\nDry run: nothing was created, changed or saved.")
    else:
        console.print(f"\nSaved in projects/{name}.toml. Re-run this command any time; finished steps are skipped.")


# =============================================================================
# Rotate and status
# =============================================================================

def cmd_rotate(ctx: Ctx, target: str | None) -> None:
    preflight(ctx)
    cfg = choose_project(ctx, target, allow_new=False)
    report = Report()
    if ctx.sbx:
        run_step(ctx, report, "Agent token", lambda: step_agent_token(ctx, cfg, force=True))
    else:
        report.add("Agent token", "pending", "run this on the computer that has sbx")
    report.show(f"Token for {cfg['name']}")
    console.print("\n  Delete the old token at https://github.com/settings/personal-access-tokens "
                  "once the new one works.")


def cmd_status(ctx: Ctx) -> None:
    preflight(ctx, grant=False)
    heading("This computer")
    if ctx.sbx:
        machine = load_machine()
        ssh = f"set up on {machine['ssh_setup']}" if machine.get("ssh_setup") else "not set up"
        paired = "yes" if machine.get("orca_paired") else "not confirmed"
        console.print(f"  {machine['host']}: sbx {machine.get('sbx_version', 'version not recorded')}, "
                      f"SSH to sandboxes {ssh}, Orca paired with other devices: {paired}")
        if not machine.get("ssh_setup"):
            console.print("  Run: uv run agentsetup.py machine")
    else:
        console.print("  No sbx here, so this computer does not host sandboxes.")
    heading("Projects")
    projects = list_projects()
    if not projects:
        console.print("  None yet. Run: uv run agentsetup.py project")
        return
    sandboxes = sandbox_names(ctx) if ctx.sbx else set()
    table = Table()
    for col in ("Project", "Repositories", "Sandbox", "Agent token", "By-hand steps left"):
        table.add_column(col)
    for cfg in projects:
        progress = cfg.get("progress", {})
        age = token_age(cfg)
        token = f"expires about {age[1]}" if age else "not set"
        box = "exists" if cfg["name"] in sandboxes else ("unknown here" if not ctx.sbx else "missing")
        left = [m for m in MANUAL_KEYS if not progress.get(m)]
        table.add_row(cfg["name"], "\n".join(cfg["repos"]), box, token, ", ".join(left) or "none")
    console.print(table)


# =============================================================================
# Entry point
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        prog="agentsetup.py",
        description="Wizard that prepares GitHub repos and a Docker sandbox for an AI-agent project.")
    parser.add_argument("command", nargs="?", choices=["machine", "project", "rotate", "status"],
                        help="omit to get a menu")
    parser.add_argument("target", nargs="?", help="a saved project name, or owner/repo")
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
                "Set up this computer to host sandboxes (once)": "machine",
                "Set up or continue a project": "project",
                "Replace a project's GitHub token": "rotate",
                "Show status": "status",
            }
            command = options[ask_select(ctx, "What would you like to do?", list(options),
                                         "Show status" if ctx.yes else None)]
        if command == "machine":
            cmd_machine(ctx)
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
