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
    uv run agentsetup.py check       the setup check for a project, any time
    uv run agentsetup.py rotate      replace a project's GitHub token
    uv run agentsetup.py status      check tools and list projects

Add --dry-run to any command to see every change without making it.

Tasks live in Linear and agents are run from Orca. The wizard touches neither:
it guides you through the few steps in each that only a person can do.

The wizard never reads or stores a token or a key. The agent's GitHub token is
pasted straight into the prompt of `sbx`, and its Linear key into Orca.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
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

# Where the labels in the by-hand steps were read off a screen. Tools move their settings
# about between versions, so every by-hand step says which version it describes.
SEEN_ON = "Orca 1.4.315, sbx 0.57.0 and Linear's web app, December 2026"

# An agent reads and updates its own Linear issue through Orca, from inside the sandbox,
# so every sandbox is allowed to reach Linear's API. A project's own hosts come on top.
REQUIRED_HOSTS = ["api.linear.app"]

# Orca's skills, installed into sbx's shared skills store by `machine`. A skill is a set
# of instructions for an agent, not a permission: the `orca` program is in the sandbox
# with or without it. (name, ticked by default, what it tells an agent how to do)
# The names are those in Orca's repo in December 2026; sbx reports any that have changed.
# Left out on purpose: linear-tickets, which is only the old name of orca-linear.
ORCA_SKILLS_REPO = "https://github.com/stablyai/orca"
ORCA_SKILLS = [
    ("orca-linear", True,
     "Read the Linear issue linked to its workspace, comment on it, move it between states, "
     "attach pull request links, set fields, search, and create follow-up issues. An agent "
     "needs this to read its own task. It also needs the project's Linear step."),
    ("orchestration", True,
     "Coordinate several agents: send messages between them, hand out tasks, wait for workers "
     "and run a coordinator loop. The basis for a separate reviewing agent, and later for "
     "agents that pick up work themselves."),
    ("orca-cli", True,
     "Operate Orca's worktrees, terminals, repos and automations, start agents in worktrees, "
     "hand work over, and use Orca's built-in browser. In a sandbox it reaches only that "
     "sandbox. The browser part works only while the host's \"Browser tab control\" is on."),
    ("computer-use", True,
     "Look at and operate desktop app windows through screenshots, clicks and typing. A "
     "sandbox has no desktop, so there it does nothing."),
    ("orca-emulator", True,
     "Drive an iOS simulator shown in Orca. For mobile projects."),
    ("orca-emulator-android", True,
     "Drive an Android emulator or device through Orca and adb. For mobile projects."),
    ("orca-per-workspace-env", True,
     "Set up Orca's per-workspace environments: every worktree boots its own runtime, a "
     "cloud sandbox, a VM or a local container, from a recipe in orca.yaml. Experimental in "
     "Orca, and a workspace run that way is outside this project's sandbox."),
]

# What to look for after the setup check's issue has been worked. (key, what was seen)
SETUP_CHECK_ITEMS = [
    ("comment", 'A "Setup check started" comment appeared on the issue'),
    ("in_progress", "The issue moved to In Progress when the draft pull request opened"),
    ("needs_you", 'Orca showed "Needs You" at the question, and your phone alerted'),
    ("review", "The pull request has the second agent's review written in it"),
    ("review_terminal", "The reviewer ran in its own Orca terminal, and that terminal was closed afterwards"),
    ("reach", "The pull request lists one host and a 403"),
    ("in_review", "The issue moved to In Review when it was marked ready"),
    ("merged_done", "After your approval the agent merged, and the issue moved to Done "
                    "with a comment linking the pull request"),
    ("branch_gone", "The branch is gone on GitHub, with nobody having deleted it"),
]
SETUP_CHECK_FILE = ".agentsetup/checks.md"
SETUP_CHECK_STATE = "Todo"      # the status the wizard gives the issue it creates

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
    # auto_enter=False: the answer is taken on Enter, not on the key. Otherwise a stray
    # Enter is held and answers the next question with its default.
    answer = questionary.confirm(message, default=default, auto_enter=False).ask()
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
    """For steps only a person can do. Never auto-confirmed, and Enter alone means no."""
    if ctx.yes or ctx.dry_run:
        return False
    answer = questionary.confirm(message, default=False, auto_enter=False).ask()
    if answer is None:
        raise Abort()
    return answer


def ask_checkbox(ctx: Ctx, message: str, choices: list[tuple[str, str, bool]]) -> list[str] | None:
    """Tick boxes. `choices` is (key, label, ticked). Returns the ticked keys, or None
    when nobody is there to answer."""
    if ctx.yes or ctx.dry_run:
        return None
    answer = questionary.checkbox(
        message,
        choices=[questionary.Choice(title=label, value=key, checked=ticked) for key, label, ticked in choices],
        instruction="(space ticks, Enter confirms)").ask()
    if answer is None:
        raise Abort()
    return answer


def copy_to_clipboard(text: str) -> bool:
    """Best effort. True if the text is now on the clipboard."""
    for tool in (["clip"], ["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"]):
        path = shutil.which(tool[0])
        if not path:
            continue
        try:
            encoding = "utf-16" if tool[0] == "clip" else "utf-8"
            done = subprocess.run([path, *tool[1:]], input=text.encode(encoding), timeout=10)
        except (OSError, subprocess.SubprocessError):
            continue
        if done.returncode == 0:
            return True
    return False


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

def seen_note(unseen: str = "") -> str:
    """Closing lines for a by-hand step: which versions its labels describe."""
    text = (f"[dim]Labels are as seen in {SEEN_ON}.\n"
            "If your screen differs, do not guess: answer no and look.")
    return text + (f"\nNot seen on a screen: {unseen}" if unseen else "") + "[/]"


def network_help(name: str) -> str:
    return ("If something in the sandbox cannot reach a site, sbx's proxy has blocked it: the request\n"
            "gets HTTP 403 with \"Approval required for HOST:443\".\n"
            "  See what was blocked:    [bold]sbx policy log[/]\n"
            f"  See the rules in force:  [bold]sbx policy ls {name}[/]\n"
            f"  Allow a host:            [bold]sbx policy allow network --sandbox {name} HOST[/]\n"
            f"To keep a host across a rebuild, add it to network_allow in projects/{name}.toml.")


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


def skills_store_dir() -> Path | None:
    """sbx's shared skills store, where its place is known: on Windows, as sbx 0.57.0 printed it."""
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return None
    store = Path(base) / "DockerSandboxes" / "sandboxes" / "state" / "agent-skills"
    return store if store.is_dir() else None


def skills_in_store(ctx: Ctx) -> set[str] | None:
    """Which of Orca's skills are in sbx's shared store. None if this sbx has no `skills` command."""
    cp = sh(ctx, [ctx.sbx, "skills", "ls"], check=False)
    if cp.returncode != 0:
        return None
    known = [name for name, _, _ in ORCA_SKILLS]
    rows = [line.split() for line in cp.stdout.splitlines() if line.split()]
    present = {row[0] for row in rows if row[0] in known}
    if not present:                          # another layout: the name is not the first column
        present = {token for row in rows for token in row if token in known}
    store = skills_store_dir()
    if store:
        present |= {name for name in known if (store / name).is_dir() or any(store.glob(f"*/{name}"))}
    return present


def step_skills(ctx: Ctx, machine: dict):
    present = skills_in_store(ctx)
    if present is None:
        return "pending", "this sbx has no `sbx skills` command; update sbx, then re-run"
    known = [name for name, _, _ in ORCA_SKILLS]
    have = [name for name in known if name in present]
    missing = [name for name in known if name not in present]
    declined = [name for name in (machine.get("skills_declined") or []) if name in missing]
    if machine.get("skills") != have and not ctx.dry_run:
        machine["skills"] = have
        save_machine(ctx, machine)
    if not [name for name in missing if name not in declined]:
        left = (f" Left out, as you chose: {', '.join(missing)}. To be asked again, remove "
                f"skills_declined from machines/{machine_file().name}" if missing else "")
        return "already", f"in the store: {', '.join(have) or 'none'}.{left}"
    lines = ["Orca's skills tell an agent how to use Orca's features. They are instructions,",
             "not permissions: the `orca` program is inside every sandbox with or without them.",
             "",
             "sbx keeps skills in one store on this computer and shows it, read-only, to every",
             "sandbox. That is why Orca's own install button fails inside a sandbox with",
             "\"Orca can't write to ~/.claude/skills\". That error is expected. Skills go in from here.",
             ""]
    for name, _, what in ORCA_SKILLS:
        where = "  [dim](already in the store)[/]" if name in present else ""
        lines += [f"[bold]{name}[/]{where}",
                  textwrap.fill(what, width=84, initial_indent="  ", subsequent_indent="  "), ""]
    note("\n".join(lines).rstrip())
    choices = [(name, name, ticked and name not in declined) for name, ticked, _ in ORCA_SKILLS if name in missing]
    picked = ask_checkbox(ctx, "Which skills should every sandbox on this computer have?", choices)
    if picked is None:                       # --yes or a dry run: take the defaults
        picked = [name for name, _, ticked in choices if ticked]
    if ctx.dry_run:
        for name in picked:
            sh(ctx, [ctx.sbx, "skills", "add", ORCA_SKILLS_REPO, "--skill", name], mutate=True)
        return "dry-run", "would add: " + (", ".join(picked) or "none")
    added, failed = [], []
    for name in picked:
        try:
            sh(ctx, [ctx.sbx, "skills", "add", ORCA_SKILLS_REPO, "--skill", name], mutate=True, interactive=True)
            added.append(name)
        except StepError:
            failed.append(name)
    machine["skills"] = [name for name in known if name in present or name in added]
    machine["skills_declined"] = [name for name in missing if name not in picked]
    save_machine(ctx, machine)
    if failed:
        return "pending", (f"added: {', '.join(added) or 'none'}. sbx refused: {', '.join(failed)}. A name may "
                           f"have changed in Orca's repo: `sbx skills add {ORCA_SKILLS_REPO}` adds every skill it has")
    if not added:
        return "skipped", "none chosen"
    return "done", f"added: {', '.join(added)}. An agent sees them from its next session"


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
    run_step(ctx, report, "Orca's skills for agents", lambda: step_skills(ctx, machine))
    run_step(ctx, report, "Pair your other computer's Orca with this one (by hand)", lambda: machine_manual(
        ctx, machine, "orca_paired",
        "This lets Orca on your laptop and phone drive the sandboxes on this computer.\n\n"
        "1. On this computer, in Orca: [bold]Settings -> Remote hosts[/]. Under \"Remote Orca servers\",\n"
        "   next to \"This computer\", choose [bold]Manage[/] and make a link for another device.\n"
        "   Use this computer's Tailscale address.\n"
        "2. On your other computer, in Orca: [bold]Settings -> Remote hosts -> Add server[/], and\n"
        "   paste the link.\n"
        "3. Pair Orca on your phone with this computer the same way.\n\n"
        "When it has worked, \"This computer\" reads \"Shared\" with a count of links.\n\n"
        + seen_note("what is behind Manage, and where a phone is paired."),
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
TEAM_RE = re.compile(r"^[A-Za-z0-9]{1,10}$")
# What may be handed to a .cmd or .bat file on Windows without cmd.exe reading it as syntax.
CMD_SAFE = re.compile(r"^[A-Za-z0-9 _.:/\\,+=@-]*$")


def project_file(name: str) -> Path:
    return PROJECTS / f"{name}.toml"


def normalize_project(cfg: dict) -> dict:
    """Accept project files written by the first version, which had one `repo`."""
    if "repos" not in cfg and "repo" in cfg:
        cfg["repos"] = [cfg.pop("repo")]
    cfg.setdefault("repos", [])
    cfg.setdefault("linear_project", "")
    cfg.setdefault("linear_team", "")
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
    team = ask_text(ctx, "Linear team key, the letters before the number in an issue id (blank to add later):", "",
                    validate=lambda v: (not v.strip() or bool(TEAM_RE.match(v.strip()))) or "Letters and numbers only, like ENG")
    cpus = ask_text(ctx, "CPU cores for the sandbox:", str(DEFAULTS["cpus"]),
                    validate=lambda v: v.strip().isdigit() or "A whole number")
    memory = ask_text(ctx, "Memory for the sandbox (for example 16g):", DEFAULTS["memory"],
                      validate=lambda v: bool(MEMORY_RE.match(v.strip())) or "Like 8g or 16g")
    agent_name = ask_text(ctx, "Name the agent's commits are made under:", f"{name}-agent")
    allow = ask_text(ctx, "Extra hosts the sandbox may reach (comma separated, blank for none; Linear is always allowed):", "")
    cfg = {
        "name": name,
        "repos": repos,
        "linear_project": linear,
        "linear_team": team.upper(),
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
    state[repo] = {"default_branch": info["default_branch"], "private": info["private"],
                   "delete_branch_on_merge": bool(info.get("delete_branch_on_merge"))}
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


def step_branch_cleanup(ctx: Ctx, cfg: dict, repo: str, state: dict):
    if state[repo].get("delete_branch_on_merge"):
        return "already", "GitHub deletes a pull request's branch when it merges"
    if repo in (cfg.get("keep_merged_branches") or []):
        return "skipped", (f"left off, as you chose. To change that, remove the repo from "
                           f"keep_merged_branches in projects/{cfg['name']}.toml")
    note("GitHub can delete a pull request's branch as soon as the pull request merges.\n\n"
         "With that on, no agent has to clean up after itself and merged branches cannot pile up.\n"
         "The default branch and tags are not touched. A branch deleted this way can be restored\n"
         "from its pull request.")
    if not ask_confirm(ctx, f"Turn it on for {repo}?", True):
        cfg.setdefault("keep_merged_branches", []).append(repo)
        save_project(ctx, cfg)
        return "skipped", "left off: a merged branch stays until someone deletes it"
    rest(ctx, "PATCH", f"repos/{repo}", {"delete_branch_on_merge": True}, mutate=True)
    if ctx.dry_run:
        return "dry-run", "GitHub would delete a pull request's branch when it merges"
    if not rest(ctx, "GET", f"repos/{repo}").get("delete_branch_on_merge"):
        raise StepError("GitHub took the change but the setting still reads off. Try it by hand:\n"
                        f"  gh repo edit {repo} --delete-branch-on-merge")
    state[repo]["delete_branch_on_merge"] = True
    return "done", "GitHub now deletes a pull request's branch when it merges"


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
        AGENTS_PATH: "holds the working agreement: how an agent reads its task, opens a draft "
                     "pull request, gets a review, waits for approval and files follow-ups. "
                     "Only the marked section is the wizard's.",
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
SANDBOX_STATE_KEYS = ["network_allow", "cloned", "claude_login", "ssh_checked", "orca_target",
                      "linear_agent", "setup_check", "setup_check_issues"]
MANUAL_KEYS = ["claude_login", "ssh_checked", "orca_target", "linear_agent", "linear_ready"]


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


def wanted_hosts(cfg: dict) -> list[str]:
    hosts = list(REQUIRED_HOSTS)
    for host in cfg.get("network_allow") or []:
        if host not in hosts:
            hosts.append(host)
    return hosts


def step_network(ctx: Ctx, cfg: dict):
    hosts = wanted_hosts(cfg)
    if cfg.get("progress", {}).get("network_allow") == hosts:
        return "already", ", ".join(hosts)
    try:
        sh(ctx, [ctx.sbx, "policy", "allow", "network", "--sandbox", cfg["name"], ",".join(hosts)], mutate=True)
    except StepError:
        # A host allowed by hand earlier may be refused as a duplicate. If every host is
        # in the sandbox's rules already, that is what was wanted.
        rules = sh(ctx, [ctx.sbx, "policy", "ls", cfg["name"]], check=False)
        if rules.returncode != 0 or not all(host in rules.stdout for host in hosts):
            raise
        mark(ctx, cfg, "network_allow", hosts)
        return "already", ", ".join(hosts) + " (the rules were there already)"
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


def wizard_repo() -> str | None:
    """owner/name of the GitHub repo this wizard is kept in, from this folder's own remote."""
    try:
        cp = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    found = re.search(r"github\.com[:/]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?\s*$", cp.stdout or "")
    return found.group(1) if found else None


def step_wizard_repo_reach(ctx: Ctx, cfg: dict):
    """The repo that holds this wizard and the working agreement should be out of an agent's
    reach. The wizard cannot see what was ticked on the token's page, so it asks the sandbox."""
    own = wizard_repo()
    if not own:
        return "skipped", "this folder has no GitHub remote, so there is nothing to check"
    if own.lower() in {repo.lower() for repo in cfg["repos"]}:
        return "skipped", f"{own} is one of this project's own repos"
    if ctx.dry_run:                  # the question would start a stopped sandbox, so not in a dry run
        return "dry-run", f"would ask the sandbox whether it can see {own}"
    if cfg["name"] not in sandbox_names(ctx) or not cfg.get("progress", {}).get("cloned"):
        return "pending", f"checked once the repos are cloned: can the sandbox see {own}?"
    info = rest(ctx, "GET", f"repos/{own}", missing_ok=True)
    if info is not None and not info.get("private"):
        return "pending", (f"{own} is public, so anyone can read it. Whether the agent's token can write "
                           "to it cannot be told from here: check the token's repository list")
    probe = f"gh repo view {shlex.quote(own)} --json name >/dev/null 2>&1 && echo agentsetup-reach-yes || echo agentsetup-reach-no"
    cp = sh(ctx, [ctx.sbx, "exec", cfg["name"], "--", "bash", "-lc", probe], check=False)
    if "agentsetup-reach-no" in cp.stdout:
        return "done", f"the sandbox cannot see {own}"
    if "agentsetup-reach-yes" not in cp.stdout:
        return "pending", f"could not ask the sandbox; by hand: sbx exec {cfg['name']} -- gh repo view {own}"
    if cfg.get("wizard_repo_allowed"):
        return "already", f"the agent's token reaches {own}; recorded as deliberate"
    note(f"[bold yellow]The agent's token reaches {own}.[/]\n\n"
         "That repo holds this wizard and the working agreement every agent follows. A token that\n"
         "covers it lets an agent read how it is set up, and push changes to its own rules.\n"
         "The repo has no rulesets, so its history is not protected either.\n\n"
         "To take it out: https://github.com/settings/personal-access-tokens\n"
         f"open the token agent-{cfg['name']}, and remove {own} from its repository access.\n"
         "Nothing in sbx needs changing. Then re-run this command.")
    if ask_confirm(ctx, f"Is it deliberate that agents can reach {own}?", False):
        cfg["wizard_repo_allowed"] = True
        save_project(ctx, cfg)
        return "done", f"the agent's token reaches {own}; recorded as deliberate"
    return "pending", f"take {own} out of the agent token's repository access"


def manual_step(ctx: Ctx, cfg: dict, key: str, text: str, pending: str, unseen: str = ""):
    if cfg.get("progress", {}).get(key):
        return "already", "confirmed on an earlier run"
    note(text + "\n\n" + seen_note(unseen))
    if ask_done(ctx):
        mark(ctx, cfg, key)
        return "done", ""
    return "pending", pending


# ----- The setup check -------------------------------------------------------

def setup_check_issue(repo: str) -> tuple[str, str]:
    """Title and description of the issue that checks a repo's setup. The agent is given
    nothing else, so that it has to read the issue by itself."""
    body = "\n".join([
        "This issue checks the setup, not the code. Do these steps in order and nothing else.",
        "Follow the working agreement in `AGENTS.md`. Do not set this issue's status yourself.",
        "",
        '1. Comment on this issue: "Setup check started."',
        f"2. Append one line to `{SETUP_CHECK_FILE}`, creating the file if it is missing:",
        "   `- YYYY-MM-DD, <this issue's id>: setup check`",
        "3. Open a draft pull request.",
        f"4. Ask {OWNER_NAME} which word to add to the end of that line, and wait for the answer. Add it.",
        "5. Have a second agent review the change. Write the outcome in the pull request.",
        '6. Under "How it was verified", give the host names from `orca host list --json`',
        "   and the status code of a request to https://example.com.",
        f"7. Mark the pull request ready and wait for {OWNER_NAME}'s approval.",
        "8. Once approved: merge, then comment on this issue with the pull request's link.",
    ])
    return f"Setup check: {repo.split('/', 1)[1]}", body


def setup_check_summary(cfg: dict) -> str:
    checks = cfg.get("progress", {}).get("setup_check") or {}
    lines = []
    for repo in cfg["repos"]:
        record = checks.get(repo)
        prefix = f"{repo.split('/', 1)[1]}: " if len(cfg["repos"]) > 1 else ""
        if not record:
            lines.append(prefix + "not run")
        elif record.get("missed"):
            total = len(record.get("seen", [])) + len(record["missed"])
            lines.append(f"{prefix}{len(record.get('seen', []))} of {total} seen on {record['date']}")
        else:
            lines.append(f"{prefix}passed on {record['date']}")
    return "\n".join(lines)


def guess_project_name(link: str) -> str:
    """A first guess at a Linear project's name, from its link. The user corrects it."""
    found = re.search(r"/project/([a-z0-9-]+?)-[0-9a-f]{8,}(?:/|$)", link or "")
    return " ".join(word.capitalize() for word in found.group(1).split("-")) if found else ""


def create_setup_check_issue(ctx: Ctx, cfg: dict, title: str, body: str) -> dict | None:
    """Create the issue in Linear through Orca's command line on this computer.
    Returns {id, url, date}, or None when the user has to create it by hand."""
    orca = shutil.which("orca")
    if not orca:
        console.print("  Orca's command line is not on this computer's PATH, so the issue is yours to create.")
        return None
    if not ask_confirm(ctx, "Create this issue in Linear now, through Orca on this computer?", True):
        return None
    if not cfg.get("linear_team"):
        team = ask_text(ctx, "Linear team key, the letters before the number in an issue id (blank to add later):", "",
                        validate=lambda v: (not v.strip() or bool(TEAM_RE.match(v.strip()))) or "Letters and numbers only, like ENG")
        if not team:
            console.print("  No team key, so the issue is yours to create.")
            return None
        cfg["linear_team"] = team.upper()
    if "linear_project_name" not in cfg:
        cfg["linear_project_name"] = ask_text(ctx, "The project's exact name in Linear (blank for no project):",
                                              guess_project_name(cfg.get("linear_project", "")))
    save_project(ctx, cfg)
    args = ["linear", "create", "--title", title, "--team", cfg["linear_team"], "--state", SETUP_CHECK_STATE]
    if cfg["linear_project_name"]:
        args += ["--project", cfg["linear_project_name"]]
    if orca.lower().endswith((".cmd", ".bat")) and not all(CMD_SAFE.match(arg) for arg in args):
        console.print("  [yellow]Not created.[/] A name here has a character that cannot be handed safely to "
                      "Orca's command line on Windows.")
        return None
    # The description goes in a file: several lines do not survive a Windows command line.
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8", newline="\n") as handle:
        handle.write(body + "\n")
    try:
        cp = sh(ctx, [orca, *args, "--body-file", handle.name, "--json"], mutate=True, check=False,
                display=f"orca {show_cmd(args)} --body-file <the description> --json")
    finally:
        try:
            os.unlink(handle.name)
        except OSError:
            pass
    out = cp.stdout or ""
    found = (re.search(r'"identifier"\s*:\s*"([A-Za-z0-9]+-\d+)"', out)
             or re.search(rf"\b({re.escape(cfg['linear_team'])}-\d+)\b", out))
    if cp.returncode != 0 or not found or re.search(r'"ok"\s*:\s*false', out):
        detail = (cp.stderr or out).strip()[-600:] or "no output"
        console.print("  [yellow]Orca did not create the issue.[/] Create it yourself from the text below. Orca said:")
        console.print(f"  {detail}", markup=False, highlight=False)
        return None
    url = re.search(r'https://linear\.app/[^\s"\\]+', out)
    issue = {"id": found.group(1).upper(), "url": url.group(0) if url else "", "date": dt.date.today().isoformat()}
    console.print(f"  [green]Created[/] {issue['id']}  {escape(issue['url'])}", highlight=False)
    return issue


def show_setup_check_issue(title: str, body: str, clipboard: bool) -> None:
    console.print("\n  Title:\n", style="bold")
    console.print(title, markup=False, highlight=False, soft_wrap=True)
    console.print("\n  Description:\n", style="bold")
    console.print(body, markup=False, highlight=False, soft_wrap=True)
    console.print()
    if clipboard and copy_to_clipboard(body):
        console.print("  The description is on your clipboard.")


def step_setup_check(ctx: Ctx, cfg: dict, repo: str, force: bool = False):
    progress = cfg.setdefault("progress", {})
    record = (progress.get("setup_check") or {}).get(repo)
    if record and not record.get("missed") and not force:
        return "already", f"passed on {record['date']}"
    name, short = cfg["name"], repo.split("/", 1)[1]
    title, body = setup_check_issue(repo)
    linear = cfg.get("linear_project") or "this project in Linear"
    note("One small task goes through the whole loop: the agent reads its issue by itself, opens a\n"
         "pull request, asks you a question, has a second agent review it, waits for your approval\n"
         "and merges. It adds one line to one file.\n\n"
         "1. The issue. The wizard creates it through Orca on this computer if it can. If it\n"
         "   cannot, create it in Linear yourself from the title and description it prints,\n"
         f"   in {escape(linear)}\n"
         f"   with the status [bold]{SETUP_CHECK_STATE}[/].\n"
         "2. In Orca, find the issue in the task list and create a workspace from it, on host\n"
         f"   [bold]{name}.sbx[/], in the project [bold]{short}[/]. Give the agent nothing else.\n"
         "3. It stops for you twice. Once with a question: answer with any word. Once for\n"
         "   approval: read the pull request, then tell it in its session that it is approved.\n"
         "   While it works, watch Orca for the reviewer's terminal appearing and going.\n"
         "4. Come back here and tick what you saw.\n\n"
         "Do not help it along. If it gets stuck, that is the finding: tick what you did see.\n\n"
         + seen_note("the dialog that creates a workspace from an issue."))
    issue = (progress.get("setup_check_issues") or {}).get(repo)
    if ctx.dry_run:
        show_setup_check_issue(title, body, clipboard=False)
        how = "through Orca" if shutil.which("orca") else "by you: Orca's command line is not on PATH here"
        return "dry-run", f"a test issue for the agent, created {how}; then a list to tick"
    if ctx.yes:
        show_setup_check_issue(title, body, clipboard=False)
        return "pending", f"run: uv run agentsetup.py check {name}"
    if issue:
        console.print(f"  The issue is [bold]{issue['id']}[/], created {issue['date']}.  {escape(issue.get('url', ''))}",
                      highlight=False)
    else:
        issue = create_setup_check_issue(ctx, cfg, title, body)
        if issue:
            progress.setdefault("setup_check_issues", {})[repo] = issue
            save_project(ctx, cfg)
        else:
            show_setup_check_issue(title, body, clipboard=True)
    if not ask_done(ctx, "Has the agent finished, or stopped for good?"):
        return "pending", f"when it has, run: uv run agentsetup.py check {name}"
    seen = ask_checkbox(ctx, "Tick everything you saw:", [(key, label, False) for key, label in SETUP_CHECK_ITEMS])
    missed = [key for key, _ in SETUP_CHECK_ITEMS if key not in seen]
    result = {"date": dt.date.today().isoformat(), "seen": seen, "missed": missed}
    if issue:
        result["issue"] = issue["id"]
    progress.setdefault("setup_check", {})[repo] = result
    waiting = progress.get("setup_check_issues") or {}
    waiting.pop(repo, None)                  # the next check gets an issue of its own
    if not waiting:
        progress.pop("setup_check_issues", None)
    save_project(ctx, cfg)
    if not missed:
        return "done", f"all {len(SETUP_CHECK_ITEMS)} seen"
    labels = dict(SETUP_CHECK_ITEMS)
    for key in missed:
        console.print(f"  [yellow]not seen:[/] {escape(labels[key])}")
    return "pending", f"{len(seen)} of {len(SETUP_CHECK_ITEMS)} seen. Not seen: {', '.join(missed)}"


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
        run_step(ctx, report, f"{repo}: delete merged branches",
                 lambda repo=repo: step_branch_cleanup(ctx, cfg, repo, state))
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
    run_step(ctx, report, "Network access for the sandbox", lambda: step_network(ctx, cfg))
    run_step(ctx, report, "Clone the repos inside the sandbox", lambda: step_clone(ctx, cfg))
    run_step(ctx, report, "Can the agent reach the wizard's own repo?",
             lambda: step_wizard_repo_reach(ctx, cfg))
    run_step(ctx, report, "SSH access to sandboxes", lambda: step_ssh_setup(ctx, machine))
    if not machine.get("skills"):
        heading("Orca's skills for agents")
        console.print("  [yellow]pending[/] none recorded for this computer. Run: uv run agentsetup.py machine")
        report.add("Orca's skills for agents", "pending", "run: uv run agentsetup.py machine")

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
    owner = repos[0].split("/", 1)[0]
    projects_text = "\n".join(f"     Host path [bold]{folder}[/]" for folder in folders)
    run_step(ctx, report, "Add the sandbox to Orca (by hand)", lambda: manual_step(
        ctx, cfg, "orca_target",
        "In Orca on this computer:\n\n"
        "1. [bold]Settings -> Remote hosts[/]. Under \"SSH hosts\" choose [bold]Add host[/].\n"
        f"2. Label [bold]{name}[/]   Host or alias [bold]{name}.sbx[/]   Username [bold]_default_user_[/]\n"
        "   Leave Port and Identity file as they are.\n"
        "3. Under Advanced, \"Browser tab control\" is on. Orca's words: \"Lets agents on this host\n"
        "   use browser tabs in its workspaces. No access to files, clipboard, or cookies.\"\n"
        "   Leave it on unless agents here should have no browser.\n"
        "4. Choose [bold]Add host[/]. There is no Test button. The first connection takes minutes,\n"
        "   while Orca installs its own server inside the sandbox. It is ready when the host\n"
        f"   reads \"Connected\", tagged \"Orca server\", and \"{name}.sbx\" is listed under Servers.\n"
        "5. Add each repo as a project on that host. Start from Create workspace; the dialog is\n"
        f"   \"Open host project\". Host [bold]{name}.sbx[/], then:\n"
        f"{projects_text}\n"
        "   and choose [bold]Add Git Project[/], not Open as Folder.\n\n"
        + network_help(name),
        f"Orca: add the SSH host {name}.sbx, then its repos as projects"))
    run_step(ctx, report, "Give the agent Linear access (by hand)", lambda: manual_step(
        ctx, cfg, "linear_agent",
        "Orca hands an agent only its issue's id and link. The agent reads the rest, and comments,\n"
        "through the Orca inside the sandbox, and that Orca needs a Linear connection of its own.\n"
        "The connection on this computer does not reach it.\n\n"
        "1. In Linear: Settings -> Account -> Security & access -> Personal API keys\n"
        "     https://linear.app/settings/account/security\n"
        f"   Create a key named [bold]agent-{name}[/]. Permissions: [bold]Read[/] and [bold]Write[/], nothing else.\n"
        "   Limit it to the team this project's issues are in. Copy the key.\n"
        "2. In Orca on this computer: [bold]Settings -> Integrations[/], Linear. Choose the host\n"
        f"   [bold]{name}.sbx[/] and paste the key there. Not into this window, and not into a chat.\n"
        "3. A 403 from Orca here means the sandbox cannot reach api.linear.app. The wizard allows\n"
        "   that host in the step \"Network access for the sandbox\"; check that step ran.\n\n"
        "What to know:\n"
        "- In Linear the agent acts as you. Nothing there tells its changes from yours.\n"
        "- Treat the key as something an agent in this sandbox can use and may be able to read.\n"
        "  That is why it gets one team and no Admin.\n"
        "- A rebuilt sandbox has lost the connection. This step then comes up again: make a new\n"
        "  key and delete the old one in Linear.\n"
        "- The agent also needs the orca-linear skill, which `machine` installs.",
        f"Linear key agent-{name}, connected in Orca for {name}.sbx",
        unseen="Orca's Linear screen with a host chosen."))
    linear = cfg.get("linear_project") or f"(none recorded yet: add linear_project to projects/{name}.toml)"
    several = ("" if len(repos) == 1 else
               "5. This project has several repos. A feature that touches more than one is a parent\n"
               "   issue with one sub-issue per repo. Consider switching on the team's auto-close for\n"
               "   parent issues, so the parent is Done when its sub-issues are.\n")
    run_step(ctx, report, "Linear (by hand)", lambda: manual_step(
        ctx, cfg, "linear_ready",
        "Tasks for this project live in Linear.\n\n"
        "1. In Linear: Settings -> Integrations -> GitHub. Check three things:\n"
        f"   - the connection for [bold]{owner}[/] reads \"Code access enabled\"\n"
        "   - \"GitHub issue sync\" reads \"No repositories linked\". Keep it so: the sync would\n"
        "     make a second copy of every task.\n"
        "   - the branch format contains " + "{{identifier}}" + ". The issue id in a branch's name is how\n"
        "     a pull request finds its issue.\n"
        "2. That page does not list the repos Linear can see. The list is on GitHub, in the\n"
        "   Linear app's settings: https://github.com/settings/installations\n"
        "   Check it covers:\n"
        + "\n".join(f"     [bold]{repo}[/]" for repo in repos) + "\n"
        f"3. The project exists: {escape(linear)}\n"
        "4. The team's pull request rules read:\n"
        "     draft opened = In Progress, opened = In Review, merged = Done.\n"
        + several +
        "\nAn issue moves when its pull request does. The agent leaves the status alone.",
        "check Linear's GitHub page, the project and the pull request rules",
        unseen="the Linear app's page on GitHub, and where the pull request rules are set."))
    for repo in repos:
        label = "Setup check" if len(repos) == 1 else f"Setup check: {repo}"
        run_step(ctx, report, label, lambda repo=repo: step_setup_check(ctx, cfg, repo))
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


def cmd_check(ctx: Ctx, target: str | None) -> None:
    preflight(ctx, grant=False)
    cfg = choose_project(ctx, target, allow_new=False)
    report = Report()
    for repo in cfg["repos"]:
        label = "Setup check" if len(cfg["repos"]) == 1 else f"Setup check: {repo}"
        run_step(ctx, report, label, lambda repo=repo: step_setup_check(ctx, cfg, repo, force=True))
    report.show(f"Setup check for {cfg['name']}")
    if not ctx.dry_run:
        console.print(f"\n  Saved in projects/{cfg['name']}.toml. `status` shows the result.")


def cmd_status(ctx: Ctx) -> None:
    preflight(ctx, grant=False)
    heading("This computer")
    if ctx.sbx:
        machine = load_machine()
        ssh = f"set up on {machine['ssh_setup']}" if machine.get("ssh_setup") else "not set up"
        paired = "yes" if machine.get("orca_paired") else "not confirmed"
        console.print(f"  {machine['host']}: sbx {machine.get('sbx_version', 'version not recorded')}, "
                      f"SSH to sandboxes {ssh}, Orca paired with other devices: {paired}")
        present = skills_in_store(ctx)
        if present is None:
            console.print("  Orca skills for agents: this sbx has no `sbx skills` command")
        else:
            have = [name for name, _, _ in ORCA_SKILLS if name in present]
            console.print(f"  Orca skills for agents: {', '.join(have) or 'none'}")
        if not machine.get("ssh_setup") or not (present or machine.get("skills_declined")):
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
    for col in ("Project", "Repositories", "Sandbox", "Agent token", "By-hand steps left", "Setup check"):
        table.add_column(col)
    for cfg in projects:
        progress = cfg.get("progress", {})
        age = token_age(cfg)
        token = f"expires about {age[1]}" if age else "not set"
        box = "exists" if cfg["name"] in sandboxes else ("unknown here" if not ctx.sbx else "missing")
        left = [m for m in MANUAL_KEYS if not progress.get(m)]
        table.add_row(cfg["name"], "\n".join(cfg["repos"]), box, token, ", ".join(left) or "none",
                      setup_check_summary(cfg))
    console.print(table)


# =============================================================================
# Entry point
# =============================================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        prog="agentsetup.py",
        description="Wizard that prepares GitHub repos and a Docker sandbox for an AI-agent project.")
    parser.add_argument("command", nargs="?", choices=["machine", "project", "check", "rotate", "status"],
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
                "Run a project's setup check": "check",
                "Replace a project's GitHub token": "rotate",
                "Show status": "status",
            }
            command = options[ask_select(ctx, "What would you like to do?", list(options),
                                         "Show status" if ctx.yes else None)]
        if command == "machine":
            cmd_machine(ctx)
        elif command == "project":
            cmd_project(ctx, args.target)
        elif command == "check":
            cmd_check(ctx, args.target)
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
