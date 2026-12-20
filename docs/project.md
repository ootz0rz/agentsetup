# Project: a self-hosted AI engineering team

_Last updated: 2026-12-20_

## What this is

A platform that lets one person run a team of AI coding agents the way a software lead runs
a team of engineers. H sets direction, writes or approves tasks, and reviews the results.
Agents do the work in isolated sandboxes on a machine that is always on. Everything is
managed through git and GitHub: branches, worktrees, pull requests and issues.

This repo, `agentsetup`, is the control repo. It holds the wizard that sets up each project
and the record of how the platform is designed.

## People

- **H**: owner, architect and lead. Approves designs, commits here, merges in project repos.
- **Agents**: Claude Code to start. Codex may come second, local models possibly later.

## Hardware

| Machine | Role |
|---|---|
| Windows desktop, 16 cores, 128 GB RAM, always on | Runs the sandboxes (`sbx`). H has created a test Claude sandbox there and it works |
| MacBook Pro | H's main client. Orca is already set up on it |
| Samsung Android phone | Checking in and steering while away |

Tailscale is already installed and is the private network between them.

## Goals

- Several projects in parallel, several agents per project.
- Work managed in git: one branch or worktree per task, changes arrive as pull requests.
- A task site that is easy to use, and free to start with. On 2026-12-20 H chose Linear, on
  its Free plan until an upgrade to Basic is needed.
- Reach everything from the laptop and the phone.
- Agents cannot see H's personal files.
- Setting up a new project is one guided command, the same on every machine.

## Hard requirements

These came from H and override convenience. Text in quotation marks is his.

1. **Repo history must survive a rogue agent.** "main thing i want to protect against is a
   rogue ai agent rewriting history and deleting everything in the repo… i dont mind if
   commits/prs land, as there is always history to fall back on".
2. **Tasks are read from their repos, never copied.** "I'd rather have some sort of solution
   that lets me view the tasks from multiple boards at one time by having it READ from all
   those repos, instead of COPYING from them all. But then also let me edit directly on
   those repos."
   _Since 2026-12-20 tasks live in Linear, outside the repos. What stands from this
   requirement: one place for each task, no copies, and edits made at the source._
3. **An agent only cares about its own repo.** The cross-project overview is "a tool just for
   me to use for overview/management... individual agents then only need to care about their
   own github repo".
4. **No broad tokens.** On the first design's token, which reached every repo on the
   account: "isn't that board token too broad??"
5. **H chooses where sandbox disks live.** "I want to be able to specify which drive to use
   for the sbx VDIs."
   _Parked 2026-12-20: "I'm ok with sbx storing at default folder for VDIs for now. I'll
   want to move it in future." Docker has no supported way to move it on Windows yet._
6. **The setup script runs under uv.** Python is fine "as long as its in a uv env".
7. **Design before changes.** "Do not modify anything yet, we haven't come up with a
   suitable design so let's think through all of these cases first".

## The workflow H wants to end up with

H, 2026-12-20, in full:

> My ideal situation is:
>
> I define a feature, sometimes with the AI, and it or I then create a set of tasks
>
> Once tasks are created, they are picked up by AI agents to begin working on. They ask me
> questions as needed, otherwise pull from backlog, implement, test, review each others
> work, and then tell me when it's finally ready for my own review.
>
> I accept, and they merge and move on.
>
> While waiting for my acceptance, they might pull from other backlog items.

Also that day: "I want to be overseeing, but not dealing with all the minutae."

What is built covers one task from start to merge. It does not yet cover agents creating
tasks, picking them up by themselves, or reviewing each other. The comparison, step by
step, is in [architecture §8](architecture.md#8-toward-agents-that-pick-up-work-themselves-open).

## Where the task system is meant to go

H's longer aim, 2026-12-20: "My real goal is to eventually be able to replace a lot of what
the /docs system in lotus repos does, with this task system that we're setting up." The
analysis of what that would and would not cover is in
[replacing-docs-with-tasks.md](replacing-docs-with-tasks.md).

## Projects

| Project | Repo | Local clone on the desktop | Tasks | State |
|---|---|---|---|---|
| lotus-workspace | `github.com/ootz0rz/lotus-workspace` (private) | `%USERPROFILE%\Workspace\_sbx\lotus-workspace` | Linear, team "AI Agents", project [Lotus Wellness Center Website](https://linear.app/hardeepme/project/lotus-wellness-center-website-04f87cd116dd/overview) | First project. Sandbox not set up yet |

A project has at least one repo and may have several (H, 2026-12-20).

`lotus-workspace` is a WordPress block theme for the Lotus Wellness Psychology Clinic site.
It used to be the agent-maintained half of a two-repo setup with the parent repo
`github.com/ootz0rz/lotus` (clone at `%USERPROFILE%\Workspace\_sbx\lotus`), around a custom
container sandbox called `lotusdocker`. H no longer wants that method, and confirmed on
2026-12-20 that `ootz0rz/lotus` is retired for good. Work happens on `lotus-workspace`
directly. Its docs still describe the old setup; the overhaul starts from
`docs/first-run.md` in that repo ([decision](decisions/2026-12-20-lotus-first-run.md)).

## Out of scope for now

| Item | Why |
|---|---|
| Repos hosted outside GitHub, such as Bitbucket | H: "we can deal with those in the future" |
| A GitHub organisation | H: later. Private repos stay on the personal account |
| Codex and local models | Start with Claude only |
| The old `lotusdocker` sandbox | Replaced by `sbx`. Reference only |
