# agentsetup

A wizard that prepares a GitHub repository and a Docker sandbox for work by AI
coding agents, and walks you through the few steps only a person can do.

It is safe to re-run. Every step first checks what already exists and skips it.

## What you need

| Tool | Where | Why |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | every computer you run this on | runs the script in its own environment |
| [GitHub CLI](https://cli.github.com) (`gh`), signed in | every computer you run this on | all GitHub changes go through it |
| Docker Sandboxes (`sbx`), signed in | the computer that hosts the sandboxes | sandbox steps |

On a computer without `sbx` the wizard does the GitHub steps and tells you to
finish on the one that has it.

## Commands

```
uv run agentsetup.py             menu
uv run agentsetup.py board       one-time: create the "Engineering HQ" project board
uv run agentsetup.py project     per project: GitHub, sandbox, guided by-hand steps
uv run agentsetup.py rotate      replace a project's tokens
uv run agentsetup.py status      check tools and list projects
```

Add `--dry-run` to any command to see every change without making it.

## What each command changes

**board** (your GitHub account, once)

- Creates the project board and its Status column, custom fields and views.
- Saves the board's number and URL in `board.toml`.

**project** (one repository)

1. Checks you are an admin of the repo.
2. Adds the labels.
3. Adds a ruleset so the default branch cannot be deleted or force-pushed.
4. Links the repo to the board.
5. Opens a pull request adding the label-sync workflow, an issue template and
   a pull request template. You review and merge it.
6. Walks you through creating the board token and stores it as a repo secret.
7. Offers to add the repo's open issues to the board.
8. Creates the sandbox with no host folders attached.
9. Walks you through creating the agent's token and hands it to `sbx`.
10. Applies any extra network allowances from the project file.
11. Clones the repo inside the sandbox and sets the agent's git identity.
12. Enables SSH access to the sandbox.
13. Guides the by-hand steps: Claude sign-in, SSH check, adding the sandbox to
    Orca, a smoke test, and the remote check from your other computer.

Your answers are saved in `projects/<name>.toml`, along with which steps are
finished, so rebuilding a sandbox is the same one command.

## How the board works

Agents cannot reach a board that lives on a personal account, so they move a
card by putting a status label on the issue. The label-sync workflow copies it
onto the board and removes the previous status label.

| Status | Label an agent sets | Whose move |
|---|---|---|
| Backlog | `status:backlog` | parked |
| Discovery | `status:discovery` | agent |
| Planning | `status:planning` | agent |
| Ready | none: set on the board | queued; only you can set it |
| In Progress | `status:in-progress` | agent |
| Blocked | `status:blocked` | you |
| Needs Human Decision | `status:needs-human` | you |
| PR Review | `status:pr-review` | you |
| QA / Verification | `status:qa` | agent |
| Done | none: set when the issue closes as completed | finished |
| Cancelled | none: set on the board | only you can set it |

The sync is one-way. If you move a card on the board, the issue keeps its old
status label until an agent sets the next one.

The whole schema (statuses, fields, labels, views, defaults) is the CONFIG block
at the top of `agentsetup.py`. Edit it and re-run `board`. Existing options keep
their identity and nothing already on the board is removed.

## The two tokens

The wizard never reads or stores a token. You paste each one into the prompt of
`sbx` or `gh`, which keep them in their own secret stores.

| Token | Kind | What it can reach | Where it lives |
|---|---|---|---|
| Agent token | fine-grained, one per project | one repo: contents, issues, pull requests | `sbx`'s secret store on the sandbox host |
| Board token | classic, `project` + `repo` scopes | **every repo on your account**, and the board | the repo's encrypted Actions secrets, as `BOARD_TOKEN` |

The board token is broad because GitHub offers nothing narrower for a board on
a personal account. The agent cannot read Actions secrets or change workflow
files with its own token. Keep it that way: never reference `BOARD_TOKEN` from
a workflow that checks out and runs repository code.

The agent token is created to expire after 90 days. `status` shows the date and
`rotate` replaces it.

## Files

```
agentsetup.py          the wizard; CONFIG block at the top
templates/             files the wizard adds to each project repo
board.toml             written by `board`
projects/<name>.toml   written by `project`: your answers and progress
```

None of these contain secrets, so all of them can be committed.

Keep this repository out of every agent token's reach. It decides what agents
are allowed to do.
