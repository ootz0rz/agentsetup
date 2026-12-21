# agentsetup

A wizard that prepares GitHub repositories and a Docker sandbox for work by AI coding
agents, and walks you through the steps only a person can do.

Tasks live in Linear. Agents are started from Orca. The wizard touches neither: it sets up
GitHub and the sandbox, then guides you through the Orca and Linear steps by hand.

It is safe to re-run. Every step first checks what already exists and skips it.

> **How far it has been tried.** The version of 2026-12-20 ran for real once, on Windows
> with `sbx` 0.57.0 and Orca 1.4.315, and its automatic steps worked. The steps added on
> 2026-12-21 have been tested only against stand-in `gh` and `sbx` programs on Linux. Start
> with `--dry-run`. By-hand steps name the versions their labels were read on.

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
uv run agentsetup.py check       the setup check for a project, any time
uv run agentsetup.py rotate      replace a project's GitHub token
uv run agentsetup.py status      check tools and list projects
```

Add `--dry-run` to any command to see every change without making it. Add `--yes` to accept
the defaults without being asked; by-hand steps stay pending.

A yes/no question is answered with `y` or `n` and then Enter. "Is this done?" defaults to
no, so a step is never marked done by accident.

## What each command changes

**machine** (the computer that hosts sandboxes, once)

1. Checks the `sbx` version.
2. Checks that `sbx` holds no global GitHub secret. A sandbox with no token of its own
   would use it. The wizard reports it and leaves removing it to you.
3. Runs `sbx setup ssh`, so each sandbox is reachable as `NAME.sbx` from this computer.
4. Installs [Orca's skills](#orcas-skills) into `sbx`'s shared store. Each is explained and
   you tick the ones you want.
5. Guides pairing Orca on your other devices with this computer.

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
3. For each repository, has GitHub delete a branch once its pull request merges. Asked
   once, default yes. Agents then never clean up after themselves.
4. For each repository, opens a pull request that adds the files listed under
   [What lands in each repository](#what-lands-in-each-repository). You review and merge it.
5. Creates the sandbox with no host folders attached.
6. Walks you through creating the agent's token and hands it to `sbx`.
7. Allows the sandbox to reach Linear's API, and any extra hosts from the project file.
8. Clones each repository inside the sandbox and sets the agent's git identity.
9. Asks the sandbox whether it can see this repository, the wizard's own, and warns if it
   can. The wizard cannot see which repositories you ticked on the token's page.
10. Guides the by-hand steps: Claude sign-in, an SSH check, adding the sandbox and its
    repositories to Orca, [giving the agent Linear access](#the-linear-key), the Linear
    checks, and the [setup check](#the-setup-check).

Your answers are saved in `projects/<name>.toml`, along with which steps are finished, so
rebuilding a sandbox is the same one command. To add a repository to a project later, add
it to `repos` in that file and re-run: the wizard protects it, opens its pull request,
replaces the token so it covers the new repository, and clones it.

What is inside a sandbox goes with it. After a rebuild the wizard does again: network,
clone, Claude sign-in, the SSH check, the Orca host, the Linear key, the setup check.

**check** runs a project's setup check again. **rotate** replaces a project's token.
**status** shows the tools, the skills in the store, each project's sandbox, when its token
expires, the by-hand steps still open, and the setup check's last result.

If something in a sandbox cannot reach a site, `sbx`'s proxy has blocked it: the request
gets HTTP 403, "Approval required for HOST:443". `sbx policy log` shows what was blocked
and `sbx policy allow network --sandbox NAME HOST` allows a host. Add the host to
`network_allow` in the project file to keep it across a rebuild.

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

- The task is a Linear issue. Orca gives the agent only its id and link, so the agent reads
  it itself: `orca linear issue --current --full`.
- In Linear the agent may read its issue, comment on it, create follow-up issues, and set
  its status where no pull request event will. It may not delete or archive anything,
  change another issue it did not create, or rewrite a description you wrote.
- The issue id goes in the branch name. That is how the pull request finds its issue.
- One issue is one branch and one pull request in one repository. A feature that touches
  several repositories is a parent issue with one sub-issue per repository.
- A draft pull request opens early (Linear: In Progress).
- Before it is marked ready, an agent that did not write the change reviews it, and the
  pull request records what that found. Marking it ready (In Review) therefore means the
  agents have finished and it is your turn.
- An agent that starts another agent, the reviewer included, starts it in an Orca terminal
  of its own, where you can see it, and closes that terminal when it is done with it.
- The agent merges once you approve, and not before. You approve by saying so in its
  session. Merging finishes the issue (Done). GitHub deletes the branch.
- Issue ids stay out of commit messages.
- When a decision is needed, the agent stops and asks. Orca shows that it is waiting.
- Follow-up work becomes a Linear issue, created by the agent and listed in the pull
  request.

In the normal flow the status changes come from the pull request rules in the Linear
team's settings, not from the agent.

## The token

This is the agent's GitHub token. The wizard never reads or stores it. You paste it into
the prompt of `sbx`, which keeps it in its own secret store on the sandbox host. It is
never written into the sandbox.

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

## The Linear key

An agent reaches Linear through the Orca inside its sandbox, and that Orca needs a Linear
connection of its own. The wizard guides it and never sees the key.

| | |
|---|---|
| Kind | personal API key from your Linear account, one per project, named `agent-<project>` |
| Reaches | the one team it is limited to. With one team for all projects, that is every project's issues |
| May | Read and Write |
| May not | Admin |
| Where it goes | pasted into Orca, Settings → Integrations → Linear, with the sandbox's host chosen |
| Lost when | the sandbox is rebuilt. Make a new key and delete the old one |

In Linear the agent acts as you; nothing there tells its changes from yours. What it may
and may not do with the key is in the working agreement. That is an agreement, not a
permission: Linear cannot grant "comment and create" without "edit and delete". Treat the
key as something an agent in that sandbox can use and may be able to read.

## Orca's skills

A skill tells an agent how to use one of Orca's features. It is a set of instructions, not
a permission: the `orca` program is in every sandbox with or without it.

`sbx` keeps skills in one store per computer and shows it read-only to every sandbox. That
is why Orca's own install button fails inside a sandbox ("Orca can't write to
~/.claude/skills"), and why `machine` installs them from the host, with `sbx skills add`.

| Skill | What it tells an agent how to do |
|---|---|
| `orca-linear` | Read its Linear issue, comment, move it, create follow-ups. Needed for an agent to read its own task |
| `orchestration` | Coordinate several agents: messages, handing out tasks, waiting for workers |
| `orca-cli` | Operate Orca's worktrees, terminals, repos, automations and built-in browser. In a sandbox it reaches only that sandbox |
| `computer-use` | Operate desktop app windows. Does nothing in a sandbox, which has no desktop |
| `orca-emulator` | Drive an iOS simulator shown in Orca |
| `orca-emulator-android` | Drive an Android emulator or device |
| `orca-per-workspace-env` | Set up Orca's per-workspace environments, an experimental feature that boots a separate runtime per workspace, outside the project's sandbox |

All are ticked by default. A skill you leave out is remembered and not offered again; remove `skills_declined` from `machines/<host>.toml` to be asked again. The names
come from listings of Orca's repo. If `sbx` refuses one, the wizard says which. Orca's repo
also has `linear-tickets`, which is only the old name of `orca-linear` and is not offered.

## The setup check

One small task that goes through the whole loop, so you can see that a project is set up.
The issue is fixed text, "Setup check: REPO". The wizard creates it in Linear through
Orca's command line on this computer (`orca linear create`), with the status Todo, after
asking once for the Linear team's key and the project's exact name. If Orca's command line
is not on PATH, or Orca refuses, the wizard prints the text and copies it for you to
create the issue yourself. Then you start an agent on it from Orca, giving the agent
nothing else. The issue has it comment on itself,
add one line to `.agentsetup/checks.md`, open a draft pull request, ask you a question,
get a second agent's review, report what its `orca` reaches and what the proxy answers,
mark the pull request ready, and merge once you approve.

Then the wizard asks what you saw:

1. A "Setup check started" comment appeared on the issue
2. The issue moved to In Progress when the draft pull request opened
3. Orca showed "Needs You" at the question, and your phone alerted
4. The pull request has the second agent's review written in it
5. The reviewer ran in its own Orca terminal, and that terminal was closed afterwards
6. The pull request lists one host and a 403
7. The issue moved to In Review when it was marked ready
8. After your approval the agent merged, and the issue moved to Done with a comment linking
   the pull request
9. The branch is gone on GitHub, with nobody having deleted it

The answer is saved with the date and shown by `status`. `uv run agentsetup.py check NAME`
runs it again at any time. It asks the agent to do nothing destructive.

## Files

```
agentsetup.py            the wizard; CONFIG block at the top
templates/               the working agreement and the pull request template
projects/<name>.toml     written by `project`: your answers and progress
machines/<host>.toml     written by `machine`: what was set up on that computer
docs/                    the design, the decisions and the to-do list
```

None of these contain secrets, so all of them can be committed.

Keep this repository out of an agent token's reach unless you mean otherwise: it decides
what agents are allowed to do. `project` checks from inside the sandbox, warns if an agent
can see it, and lets you record that this is deliberate.
