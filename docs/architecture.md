# Architecture

_Last updated: 2026-12-20_

The design of the platform. Every section is marked:

- **Settled**: agreed with H. The reasoning is in [decisions/](decisions/README.md).
- **Proposed**: put forward, not yet agreed. Nothing may be built on it.
- **Open**: no proposal yet, or waiting on an answer.

"Settled" means the decision is made. It does not mean it has been tried: almost nothing
here has run yet. What has and has not been checked is in [facts.md](facts.md).

## Overview

```
MacBook (Orca) ───┐
                  ├── Tailscale ──► Windows desktop, always on
Android phone ────┘                   │
                                      ├── sbx sandbox: lotus-workspace
                                      │     its own clone of the repo, Claude Code,
                                      │     its own Docker daemon, no host folders
                                      ├── sbx sandbox: next project
                                      └── ...

github.com, H's personal account
  one private repo per project: code, branches, pull requests, issues
  agentsetup (this repo): no agent can reach it
```

## 1. Where agents run. Settled

- One sandbox per project, on the desktop, created by `sbx`. A project with several repos
  has them all in the one sandbox (H, 2026-12-20).
- No host folder is attached. The repo is cloned inside the sandbox, at
  `/home/agent/workspace/<repo>`. The agent cannot see H's files because none are there.
- Claude Code is the agent. Codex can be added to a sandbox later as a mixin.
- Starting size per sandbox: 8 CPUs, 16 GB memory. The desktop has 16 cores and 128 GB.
- The clone on the Windows side (`%USERPROFILE%\Workspace\_sbx\<repo>`) is H's own copy. No
  agent works in it. It doubles as the off-GitHub backup, see section 3.

## 2. What an agent can reach. Settled

- One fine-grained GitHub token per project, limited to that project's repos and no others.
- Permissions: Contents and Pull requests, read and write. Never Administration, Workflows
  or Secrets.
- The Issues permission was dropped on 2026-12-20. Tasks live in Linear (section 5), so an
  agent has no reason to touch GitHub issues. H: "yes we can switch to doing all task
  management in Linear for now".
- The token expires after 90 days. The wizard's `status` shows the date and `rotate` replaces it.
- H pastes the token into `sbx secret set github`. `sbx` keeps it on the host and adds it to
  requests through a proxy, so the token is not inside the sandbox.
- The wizard never reads or stores a token. No token is ever pasted into a chat.
- `agentsetup` is outside every agent token's reach.

**Open point: on GitHub the agent is H.** The token belongs to H's account, so every issue
comment, status change and pull request the agent makes is recorded as H. Commits carry the
agent's git identity (`agent@sandbox.local`), but nothing else does. This matters once
issues hold decisions and approvals, see [replacing-docs-with-tasks.md](replacing-docs-with-tasks.md)
gap 4. Giving agents their own GitHub identity (a second account or a GitHub App) has not
been discussed.

## 3. Protecting the repo. Settled

H's requirement: a rogue agent must not be able to rewrite history or delete everything.
Commits and pull requests landing unreviewed is acceptable.

| Layer | What it stops |
|---|---|
| Token limited to one repo, no Administration | Deleting the repo, changing its rules, touching other repos |
| Ruleset on the default branch: no deletion, no force push, nobody exempt | Rewriting or deleting `main` |
| A nightly `git pull --ff-only` into the Windows clone | Loss of history even if GitHub's copy is damaged. A rewritten `main` makes the pull fail, which is also the alarm |

Not covered:

- **Branches other than the default.** An agent can delete or force-push them.
- **Everything that is not git.** Tasks live in Linear (section 5). What protects them there
  is different: an agent holds no Linear key, or one that cannot change or delete, and a
  deleted issue can be restored for 30 days. There is no copy on H's disk unless one is
  added (roadmap H16).

## 4. Reaching it remotely. Settled in outline, not tried

- Tailscale is the only way in. Nothing is exposed to the internet.
- `sbx setup ssh` gives each sandbox the host name `NAME.sbx`, usable from the desktop only.
- Orca on the desktop adds each sandbox as an SSH target.
- The Mac's Orca connects to the desktop's Orca. The phone uses Orca Mobile.

**The risk:** nobody has confirmed that the Mac's Orca can drive a sandbox that is an SSH
target of the desktop's Orca. This is the first thing to try once a sandbox is connected.
If it fails, the fallback is SSH from the Mac to the desktop over Tailscale and onward.

## 5. Tracking work. Linear

**Settled (H, 2026-12-20):**

- Tasks live in Linear. H is on the Free plan for now and will move to Basic when needed:
  "I'm using free Linear plan from now until we need to upgrade". Free allows 250 issues
  and 2 teams.
- One team for all projects to begin with. A team per project stays an option.
- The rule from the first rejected design still holds: one place for tasks, nothing copied.
- **Two tools, two jobs.** Orca tells H when an agent needs him. Linear is the record of
  the work: what is planned, in progress and finished. H: "I like having ORCA tell me when
  an agent needs me, and then Linear is just the source of truth for work we're doing,
  finished, etc.."
- Six stages, moved by H and by Linear's pull request rules. Agents start with no Linear
  key. Detail under "Stages" below.

Records: [tracking model](decisions/2026-12-20-tracking-model.md) ·
[self-hosted tracker](decisions/2026-12-20-self-hosted-tracker.md) ·
[Orca-native tracker](decisions/2026-12-20-orca-native-tracker.md).

**Why Linear:** Orca reads it natively, on the desktop and on the phone. Agents need no
seats. A key can be limited by permission and by team. Status follows pull requests.

**As set up by H on 2026-12-20:** workspace `hardeepme`; team "AI Agents"; project
[Lotus Wellness Center Website](https://linear.app/hardeepme/project/lotus-wellness-center-website-04f87cd116dd/overview);
Linear's GitHub integration connected to `lotus-workspace`.

**A project is not a repo** (H, 2026-12-20). A Linear project has at least one repo and may
have several, such as a backend and a frontend. Tasks may be told apart by repo, and one
feature can span both.

**Proposed, not agreed:**

| Need | How |
|---|---|
| A project's tasks | One Linear project per product, inside the one team |
| Which repo a task is for | A label, used only in projects with more than one repo |
| A feature that spans repos | A parent issue with one sub-issue per repo. Each sub-issue is one agent task, one worktree and one pull request, in one repo |
| H's own key, in Orca on the Mac | Read and Write, not Admin, limited to the team. One key per place, so each can be revoked alone |
| Stages | The team's statuses, defined once and shared by every project |
| H's view across projects | The team's board and views, in Linear or in Orca's task list |
| Status moves by itself | Linear's GitHub integration moves an issue as its pull request opens and merges. No agent key is involved |
| GitHub issues | Not used. Linear's two-way sync of GitHub issues stays off; it would make a second copy |
| What an agent holds, to start | No Linear key (agreed). Orca puts the task into the agent's prompt, and the pull request carries the issue id |
| What an agent might hold later | Its own identity as a Linear app, limited to read, create issues and create comments |
| The agent's GitHub token | Contents and Pull requests only. The Issues permission is no longer needed (section 2) |

### Stages and what an agent may do in Linear

_Proposed 2026-12-20 and agreed by H the same day: the first row of the table, six stages,
no Linear key for agents._ A stage is only useful if something can set it. Status can be
moved by H, by Linear's pull request rules, or by an agent whose key has Write. So the
stage list follows from the agent's access.

| Agent's access in Linear | What moves status | Stages that work | What it costs |
|---|---|---|---|
| None | Pull request rules and H | Backlog, Ready, In Progress, In Review, Done, Canceled | Nothing. The agent asks its questions in the pull request |
| File and comment only | Pull request rules and H | The same six | Nothing more. The agent can also comment on the task and file follow-ups for H to accept. With a key from H's account these do **not** notify H; see below |
| Change issues too (Write) | The agent as well | All 11 of the earlier schema, including Planning, Blocked, Needs Human Decision and QA | The agent can edit and delete. Linear's 30-day restore is the safety net, and "only H sets Ready" becomes a convention |

How the six would move:

| Stage | Set by |
|---|---|
| Backlog | H, when a task is parked |
| Ready | H, to hand a task to an agent |
| In Progress | Linear, when the agent opens a draft pull request |
| In Review | Linear, when the pull request is marked ready |
| Done | Linear, when the pull request merges |
| Canceled | H |

**How H knows something needs him** (H asked, 2026-12-20). Not from a Linear status, with
six stages. Two signals:

| When | Signal | Where |
|---|---|---|
| An agent stops mid-task for a question or a permission | Orca marks the worktree "Needs You", sends a desktop notification and alerts the phone | Orca |
| The work is ready | The issue moves to In Review when the pull request is marked ready | Linear, and Orca's task list |

**Correction, 2026-12-20.** An earlier version of this section said an agent's comment
would reach H's Linear inbox. That is wrong when the agent uses a key from H's account.
Linear does not notify a person about their own activity, and with H's key the agent is H.
The same holds on GitHub. For Linear itself to notify H, the agent needs its own identity:
installed as a Linear app, which is free and takes no seat (roadmap C25).

**Agreed by H, 2026-12-20:** start with no Linear key for the agent. Orca says when an
agent is waiting; Linear shows the state of the work. Kept as later options: the agent as a
Linear app with file-and-comment rights, if H wants Linear to notify him or agents to file
follow-ups under their own name; and more stages, which need the agent to be able to change
issues.

Still to settle: the stage names. Proposed: keep Linear's own (Backlog, Todo, In Progress,
In Review, Done, Canceled), with Todo meaning "ready for an agent". And the pull request
rules on the team (Team settings, Issues, Rules). Under discussion on 2026-12-20:

| Rule | Proposed | Why |
|---|---|---|
| Draft opened | In Progress | The agent is working |
| Opened, or marked ready | In Review | The agent's way of saying "ready for H". It stands in for a review request, which an agent acting as H cannot make |
| Review request or activity | In Review | Harmless; fires once agents have their own GitHub identity |
| Ready for merge | No action | Needs an approval or checks. H cannot approve his own pull request and lotus has no checks |
| Merged | Done | |
| Closed without merging | No action | The work did not land, so the task is not done. H decides |

H's aim, which the table approximates: In Review means "waiting for my review" and nothing
else. The exact version needs agents to have their own GitHub identity (roadmap H7).

Proposed convention for agents: put the issue id in the branch name or the pull request,
not in commit messages. The "opened" rule covers commits too, and a commit that names an
issue might move it to In Review while the pull request is still a draft (roadmap C29).

**What one team costs.** Linear limits a key by team, not by project. With one team, an
agent's key reaches every project's tasks in it: it can read them all, and file or comment
anywhere. It still cannot change or delete. Moving a project into its own team later
restores the fence. Free allows 2 teams and Basic 5.

**Not known yet** (roadmap C22–C26):

- Which Linear connection an agent's `orca linear` commands use when the agent runs in a
  sandbox that is an SSH target: the sandbox's own, or the desktop's. Orca keeps one
  connection per host and documents paired servers, not SSH targets. This decides where a
  limited key has to sit.
- Whether pull requests from two repos can link to the same Linear issue.
- Whether Orca's agent commands work with a key that lacks Write. They create and update
  issues; updating needs Write. With Write, the agent can also delete, and Linear's 30-day
  restore becomes the safety net.
- Whether Linear has custom fields, or H's field list becomes labels.

**Given up by choosing a hosted tracker:**

- The task data is on Linear's servers. The built-in fallback is restoring a deleted issue
  within 30 days. Whether to add an export or backup is roadmap H16.
- Through Orca's connection an agent's changes show as H. A separate identity would mean
  installing the agent as a Linear app, which is free; whether Orca can work that way is
  roadmap C25.

## 6. Where sandbox disks live. Default for now

**Decided by H, 2026-12-20:** leave sandbox disks in the default location for now. "I'm ok
with sbx storing at default folder for VDIs for now. I'll want to move it in future."

By default everything is under `%LOCALAPPDATA%\DockerSandboxes` on the system drive, as
virtual disk images. What follows is what was found about moving it, kept for when H comes
back to this.

**Found 2026-12-20:** Docker has no supported way to do this on Windows. An open issue on
its tracker asks for one. What exists:

| Method | State |
|---|---|
| `SANDBOXES_STORAGE_ROOT`, an environment variable | In `sbx` since 0.29.0. Seen working on macOS. Not known on Windows |
| A folder junction from the default location to another drive | Passed around by users. One reports it working, one reports it broken in newer versions |
| The installer's folder option | Moves the program only, not the data |

Whatever the method, the target drive must be NTFS. Recent versions refuse anything else.

So a move would have to be tried on H's desktop first (roadmap C10). If neither method
works, the fallbacks are to cap each sandbox's disk sizes at creation, or to wait for
Docker. Moving later means moving existing sandboxes, or rebuilding them; the wizard can
rebuild a project's sandbox from its project file.

## 7. The wizard

`agentsetup.py` is a single-file script run with `uv run`. The version in the repo was
tested only against stand-ins for `gh` and `sbx`. It has never touched real GitHub, real
`sbx`, or Windows, and its tracking parts implement a design H rejected.

### Revised outline

_Proposed 2026-12-20. Not agreed. No code has been changed._

**Commands**

| Command | When | What |
|---|---|---|
| `machine` (new) | Once per computer that hosts sandboxes | Checks tools. Runs `sbx setup ssh`. Moving sandbox storage is left out for now (section 6) |
| `project` | Once per project | A sandbox and one or more repos. Steps below |
| `rotate` | When a token nears expiry | Replaces a project's GitHub token |
| `status` | Any time | Tools, projects, token expiry |
| `board` | — | Removed. Tasks live in Linear |

**`project`, step by step**

| # | Step | Done by | Against the first version |
|---|---|---|---|
| 1 | Project details: name, repos, Linear project link, sandbox size | Wizard asks, saves to the project file | Now one or more repos, and the Linear link |
| 2 | Each repo: confirm admin rights, add the ruleset on the default branch | Wizard | Kept |
| 3 | Each repo: a pull request adding the pull request template and the agent working agreement | Wizard opens it, H merges | No workflow file, no issue form, no labels |
| 4 | Create the sandbox, with no host folders | Wizard | Kept |
| 5 | The agent's GitHub token: the project's repos only, Contents and Pull requests | H creates it and pastes it into `sbx` | Issues dropped. One token covers all the project's repos |
| 6 | Network allowances from the project file | Wizard | Kept |
| 7 | Clone each repo inside the sandbox, set the git identity, check access | Wizard | Now several repos |
| 8 | Claude sign-in in the sandbox | H, guided | Kept |
| 9 | Add the sandbox to Orca as an SSH target | H, guided | Kept |
| 10 | Linear: the repo is in Linear's GitHub integration, and the Linear project exists | H, guided | New |
| 11 | End-to-end check: a Linear issue, a worktree from it in Orca, a draft pull request (In Progress), marked ready (In Review), merged (Done); and the agent asks a question, which shows as "Needs You" on the Mac and the phone | H, guided | New |

Removed from the first version: the `board` command, status labels, the board-sync
workflow, the `BOARD_TOKEN` step, the GitHub issue form, linking the repo to a board, and
adding issues to a board.

**The agent working agreement** that step 3 adds to each repo. A short file the agent
reads:

- Your task is the Linear issue Orca gives you. You have no access to Linear.
- Put the issue id in your branch name.
- Open a draft pull request early. Mark it ready when you want H's review. If H asks for
  changes, put it back to draft while you work.
- Keep issue ids out of commit messages.
- If you need a decision, stop and ask. Orca will flag it.
- List follow-up work in the pull request description. H turns it into issues.

**Settled by H on 2026-12-20:** one sandbox holds all of a project's repos; the Issues
permission is dropped; storage stays in the default location for now.

**Open points**

- H has not yet said go on changing the code.
- Whether the sandbox needs a Linear connection of its own for Orca to link a worktree to
  an issue (C22). The outline assumes not. The end-to-end check in step 11 will show.
- Where the working agreement lives. Proposed: `AGENTS.md` at the repo root, with one line
  in `CLAUDE.md` pointing to it where a `CLAUDE.md` exists.

## 8. Repos outside GitHub. Deferred

H: "There will be non github repos at some point but we can deal with those in the future."

What is known: `sbx` signs in to GitHub out of the box and to GitLab and Gitea through kits;
no Bitbucket kit was found. Everything in section 5 is GitHub-only. A repo hosted elsewhere
would need either its tasks kept on GitHub while its code lives elsewhere, or a different
tracker.
