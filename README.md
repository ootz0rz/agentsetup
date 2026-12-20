# agentsetup

A wizard that prepares GitHub repositories and a Docker sandbox for work by AI coding
agents, and walks you through the steps only a person can do.

Tasks live in Linear. Agents are started from Orca. The wizard touches neither: it sets up
GitHub and the sandbox, then guides you through the Orca and Linear steps by hand.

It is safe to re-run. Every step first checks what already exists and skips it.

> **Not yet run for real.** As of 2026-12-20 the wizard has been tested only against
> stand-in `gh` and `sbx` programs on Linux. It has not touched GitHub, a real sandbox, or
> Windows. Start with `--dry-run`.

## What you need

| Tool | Where | Why |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | every computer you run this on | runs the script in its own environment |
| [GitHub CLI](https://cli.github.com) (`gh`), signed in | every computer you run this on | all GitHub changes go through it |
| Docker Sandboxes (`sbx`) 0.42.0 or later, signed in | the computer that hosts the sandboxes | sandbox steps |

On a computer without `sbx` the wizard does the GitHub steps and tells you to finish on the
one that has it.

## Commands

```
uv run agentsetup.py             menu
uv run agentsetup.py machine     once per computer that hosts sandboxes
uv run agentsetup.py project     per project: repos, sandbox, guided by-hand steps
uv run agentsetup.py rotate      replace a project's GitHub token
uv run agentsetup.py status      check tools and list projects
```

Add `--dry-run` to any command to see every change without making it. Add `--yes` to accept
the defaults without being asked; by-hand steps stay pending.

## What each command changes

**machine** (the computer that hosts sandboxes, once)

1. Checks the `sbx` version.
2. Checks that `sbx` holds no global GitHub secret. A sandbox with no token of its own
   would use it. The wizard reports it and leaves removing it to you.
3. Runs `sbx setup ssh`, so each sandbox is reachable as `NAME.sbx` from this computer.
4. Guides pairing Orca on your other devices with this computer.

Sandbox disks stay in `sbx`'s default location. Moving them is not handled yet.

**project** (one sandbox and one or more repositories)

A project is not a repository. It has at least one, and may have several, for example a
backend and a frontend. One sandbox holds all of them and one token covers exactly them.

1. Asks for the repositories, a name, the link to the project in Linear, and the sandbox
   size. Checks you are an admin of every repository before changing anything.
2. For each repository, adds two rulesets: the default branch cannot be deleted or
   force-pushed, and existing tags cannot be moved or deleted. Nobody is exempt, you
   included, because an agent works under your account. New tags can still be created.
   To move or delete a tag yourself, switch the tag ruleset off in the repository's
   settings first.
3. For each repository, opens a pull request that adds the files listed under
   [What lands in each repository](#what-lands-in-each-repository). You review and merge it.
4. Creates the sandbox with no host folders attached.
5. Walks you through creating the agent's token and hands it to `sbx`.
6. Applies any extra network allowances from the project file.
7. Clones each repository inside the sandbox and sets the agent's git identity.
8. Guides the by-hand steps: Claude sign-in, an SSH check, adding the sandbox to Orca,
   the Linear checks, and an end-to-end check.

Your answers are saved in `projects/<name>.toml`, along with which steps are finished, so
rebuilding a sandbox is the same one command. To add a repository to a project later, add
it to `repos` in that file and re-run: the wizard protects it, opens its pull request,
replaces the token so it covers the new repository, and clones it.

**rotate** replaces a project's token. **status** shows the tools, each project's sandbox,
when its token expires, and the by-hand steps still open.

## What lands in each repository

All through one pull request. Nothing is written to the default branch directly.

| File | What the wizard does |
|---|---|
| `AGENTS.md` | Adds the working agreement as a marked section. Creates the file if it is missing. Anything else in the file is left as it is |
| `CLAUDE.md` | Adds a short marked block that points to `AGENTS.md` and imports it. Creates the file if it is missing. Anything else in the file is left as it is |
| `.github/pull_request_template.md` | Adds the template. A template the repository already has is left alone |

Claude Code reads `CLAUDE.md` and does not read `AGENTS.md`. The line `@AGENTS.md` in the
pointer block is what makes it load the agreement, so it must stay outside backticks.

Text between the wizard's marker comments is replaced when you re-run after changing a
template. Everything outside the markers belongs to the repository.

## The working agreement

`templates/working-agreement.md` is the text. In short:

- The task is the Linear issue Orca attached to the workspace. The agent has no access to
  Linear.
- The issue id goes in the branch name. That is how the pull request finds its issue.
- One issue is one branch and one pull request in one repository. A feature that touches
  several repositories is a parent issue with one sub-issue per repository.
- A draft pull request opens early (Linear: In Progress).
- Before it is marked ready, an agent that did not write the change reviews it, and the
  pull request records what that found. Marking it ready (In Review) therefore means the
  agents have finished and it is your turn.
- The agent merges once you approve, and not before. You approve by saying so in its
  session. Merging finishes the issue (Done).
- Issue ids stay out of commit messages.
- When a decision is needed, the agent stops and asks. Orca shows that it is waiting.
- Follow-up work is listed in the pull request description.

The status changes come from the pull request rules in the Linear team's settings, not from
the agent.

## The token

The wizard never reads or stores a token. You paste it into the prompt of `sbx`, which keeps
it in its own secret store on the sandbox host. It is never written into the sandbox.

| | |
|---|---|
| Kind | fine-grained personal access token, one per project |
| Reaches | only the project's repositories |
| May | read and write Contents and Pull requests |
| May not | anything else: no Issues, Administration, Workflows or Secrets |
| Expires | after 90 days. `status` shows the date and `rotate` replaces it |

With that token an agent can push branches and open pull requests. It cannot delete the
repository, change its settings or rulesets, or edit workflow files, and the rulesets stop
it deleting or force-pushing the default branch, and moving or deleting a tag. It can still
create a new tag.

The token also lets an agent merge a pull request. The working agreement allows that once
you have approved, and not before. Nothing on GitHub enforces the "not before": the agent
works under your account, and GitHub does not let an account approve its own pull request,
so a required-approval rule cannot be used. It could be, if agents had a GitHub identity
of their own.

## Files

```
agentsetup.py            the wizard; CONFIG block at the top
templates/               the working agreement and the pull request template
projects/<name>.toml     written by `project`: your answers and progress
machines/<host>.toml     written by `machine`: what was set up on that computer
docs/                    the design, the decisions and the to-do list
```

None of these contain secrets, so all of them can be committed.

Keep this repository out of every agent token's reach. It decides what agents are allowed
to do.
