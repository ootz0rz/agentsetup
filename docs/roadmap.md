# Roadmap and to-do list

_Last updated: 2026-12-20 · Status: ✅ done · 🔄 in progress · ⬜ not started · ⏸ parked_

The single list of what is done, in progress and next. If a to-do is not here, it is not
tracked. Design detail lives in [architecture.md](architecture.md); reasons live in
[decisions/](decisions/README.md).

## Where we are

The tracker is chosen and working: Linear, connected to Orca on H's Mac (2026-12-20). The
tracking model is agreed and Linear's rules are set: Orca for attention, Linear for the
record. Sandbox storage stays in the default location for now. Next: H's go on revising
the wizard's code (H23), after committing the repo as it stands (H11). No sandbox, token or ruleset has been created
for any project. The wizard exists as files in this repo,
has not been run for real, and is behind the design.

## Waiting on H

Answers that unblock the next step. Numbered so they can be referred to.

**Answered 2026-12-20:** H13. H first chose a self-hosted tracker
([decision](decisions/2026-12-20-self-hosted-tracker.md)), then relaxed it: the tracker must
work with Orca's task list, and self-hosting is optional
([decision](decisions/2026-12-20-orca-native-tracker.md)). H3 and H4 depend on which tracker
is chosen. H15 is settled by this: Orca stays the launcher. **H14 answered: Linear**, Free
plan to start (250 issues, 2 teams), one team for all projects to begin with. **H3 and H19 answered:** Orca tells H when an
agent needs him; Linear is the record of the work; six stages; agents start with no Linear
key.

| # | Question | Unblocks |
|---|---|---|
| H1 | ~~Deferred by H: default location for now, move later.~~ Which drive should hold the sandbox disks? | — |
| H22 | ~~Answered: yes, one sandbox holds all of a project's repos.~~ | — |
| H23 | Say go on revising the wizard's code to the outline ([architecture §7](architecture.md#revised-outline)). The three open points in it are answered | Phase 6 |
| H2 | ~~Superseded: tasks are in Linear.~~ Is the issue-carries-everything design on GitHub the one to go with? | — |
| H3 | ~~Answered: it does not show in Linear. Orca's "Needs You" is the signal.~~ How should "this needs me" show? | — |
| H4 | Which of the earlier fields still matter (Priority, Effort, dates, Risk, Complexity, Approval, Agent role, Agent session), and how they map onto Linear (C26) | Phase 3 |
| H5 | Which way to go on moving `docs/` onto tasks: A, B or C? ([analysis](replacing-docs-with-tasks.md#options)) | Phase 5 |
| H6 | Is a nightly one-way export of issues to a place agents cannot reach acceptable as a backup? It is a copy, but nothing reads from it | Phases 5, 11 |
| H7 | Should agents get their own GitHub identity? More rests on it than attribution: without one, an agent cannot request H's review, H cannot approve its pull requests, and neither GitHub nor Linear notifies H about what an agent does | Phases 3, 6 |
| H8 | Should this repo's to-dos move from this file into issues on the `agentsetup` GitHub repo, once the status scheme is agreed? | This file |
| H9 | Add the other agent's architecture brief to this repo under `docs/reference/`? Today it exists only as a chat attachment | Nothing; context |
| H10 | Add a "superseded" banner to `README.md`? It still describes the rejected design | Nothing; safety |
| H17 | Six stages are agreed. Still open: the names. Proposed: keep Linear's own, with Todo meaning "ready for an agent" ([architecture §5](architecture.md#stages-and-what-an-agent-may-do-in-linear)) | Phase 3 |
| H18 | ~~Answered: a project has at least one repo and may have several.~~ Still to agree: a label for the repo, and a sub-issue per repo for a feature that spans repos | Phase 3 |
| H19 | ~~Answered: nothing to start with.~~ What may an agent do in Linear? An app identity with file-and-comment rights stays a later option | — |
| H20 | ~~Answered: yes. All task management is in Linear.~~ | — |
| H14 | ~~Answered: Linear.~~ Which tracker? | — |
| H21 | Auto-close stale issues is on for the team: untouched for 6 months sets Canceled. It skips issues in an unfinished project. Leave it, or switch it off so nothing in the record changes by itself? | Phase 3 |
| H16 | Is it acceptable that tasks live on a hosted service, with Linear's 30-day restore as the only built-in fallback? If not, do you want an export or backup added? | Phase 3, 11 |
| H15 | ~~Settled: Orca stays the launcher.~~ Should the tracker also start agents when a task is assigned? | — |
| H13 | ~~Answered: self-hosted.~~ Which route for the task system: stay on GitHub with agents read-only on issues, or self-host a tracker with per-action roles? If the second, which candidate to try first ([analysis](replacing-docs-with-tasks.md#route-2-a-self-hosted-tracker)) | Phases 3, 5, 6. Decide this before H2–H4 |
| H12 | ~~Superseded by H19 and H20.~~ Should agents have read-only access to issues, and write only through git and pull requests? Proposed 2026-12-20 as the answer to the protection gap ([analysis](replacing-docs-with-tasks.md#variant-agents-read-issues-and-write-only-to-git)) | Phases 3, 5, 6 |
| H11 | Review and commit what is in this repo. As of 2026-12-20 the local repo has no commits, so the wizard and all of `docs/` exist only as files on the desktop | Keeping this record at all |

## To check before relying on it

Things we expect but have not seen work. Each should be tried on a throwaway issue or
sandbox, not on real work. Results go into [facts.md](facts.md).

| # | Check | How |
|---|---|---|
| C1 | A fine-grained token with Issues write can set an issue's status | One API call with a test token on a test issue |
| C2 | The same token can set issue type and field values | As C1. The docs say this needs push access; H owns the repo, so his token should qualify |
| C3 | What the Draft status does: who can see a draft issue, and whether agents can | Create one in `agentsetup` and look |
| C4 | Whether the issue history shows who changed a status, and when | Change a status and read the timeline |
| C5 | What the agent token can destroy: delete an issue, a comment, an artifact. What can be recovered afterwards | Try each on a test issue |
| C6 | The issues dashboard: a saved search across repos filtered by `status:`. Whether it offers a board or only lists | In the browser |
| C7 | "Sync with issue status" on a Project owned by a personal account | Create a test Project, turn it on, move a card |
| C8 | The Mac's Orca, through the desktop's Orca, can drive a sandbox | After phase 7 |
| C9 | Orca shows issue status. GitHub's phone app shows and edits it | Look |
| C10 | Sandbox storage can be moved to another NTFS drive on H's desktop. Docker has no supported way. Try the `SANDBOXES_STORAGE_ROOT` variable first, then a folder junction, with H's test sandbox as the thing at risk | Phase 4. Needs H1 |
| C11 | Sandboxes come back after Windows restarts | Phase 11 |
| C12 | The `gh` in the sandbox is 2.103.0 or later, needed for `gh issue artifact` | `gh --version` in a sandbox |
| C13 | The wizard works on real GitHub, real `sbx`, and Windows | Phase 7, starting with `--dry-run` |
| C14 | A token with Pull requests write and Issues read cannot change a plain issue: no comment, edit, label, status change, or comment deletion. H12 depends on this | Try each on a test issue. Expect a refusal every time |
| C15 | With that same token, a pull request that names an issue still links to it, moves its status, and closes it on merge | Open a draft PR with "Fixes #n" on a test issue |
| C16 | A GitHub App's one-hour token can be handed to `sbx` and replaced while a sandbox runs | Only if agents get their own identity (H7) |
| C17 | Where a self-hosted tracker would run on the desktop: is there a Docker engine besides `sbx`, and on which drive would its data sit | Only if H13 picks self-hosting. Look, then ask H |
| C18 | A sandbox can reach a tracker on the desktop through `sbx`'s network policy | Only if H13 picks self-hosting |
| C19 | The chosen tracker, installed and tried: an agent account that can create, comment and move tasks is refused when it tries to delete | Only if H13 picks self-hosting |
| C20 | Trial script, run on each candidate with one agent account: create a task, comment, move it, try to delete H's task, try to delete its own, edit H's description and restore it. Then H checks the history, opens it on the phone, and links a pull request | Phase 3 |
| C21 | Whether Plane's Community edition has the Trash that the commercial edition got in November | Only if a self-hosted tracker comes back into play |
| C30 | When an agent converts its pull request back to a draft after H asks for changes, does Linear move the issue back to In Progress? | First real agent task |
| C29 | Does a pushed commit that names an issue move it to In Review while its pull request is still a draft? The team's "opened" rule covers commits too | First real agent task |
| C27 | Two pull requests in two repos, both naming the same Linear issue: do both link, and when does the issue move? | Phase 3, once a second repo is connected |
| C22 | Linear with Orca on a sandbox. First find out which connection an agent's `orca linear` commands use there: the sandbox's own or the desktop's. A bug report says agents on a remote Orca host use that host's connection, not the Mac's. Then put a key limited to one team and to read, create issues and create comments in that place. Does Orca's task list work, and do the agent's commands? | Phase 3. H creates the workspace and the keys; no key passes through an agent or a chat |
| C23 | With that limited key: the agent is refused when it tries to change or delete an existing issue. Then, with Write added: what it can destroy and whether H can restore it | Phase 3 |
| C24 | Linear's GitHub integration moves an issue when the agent's pull request opens and merges, without the agent's key having Write | Phase 3 |
| C25 | Whether an agent installed as a Linear app (its own name, no seat) can be used from Orca instead of a personal key, or has to talk to Linear directly. This is what would make Linear notify H about an agent's comment | Phase 3 |
| C28 | With an agent running in a sandbox: when it stops for a question, does Orca's "Needs You" show on the Mac and reach the phone? | Phase 8 |
| C26 | Whether Linear has custom fields, and how H's field list would map if not | Phase 3 |

## Phases

1. ✅ **Requirements and first design pass.** Hardware, goals, hard requirements, the other
   agent's brief reviewed. ([project.md](project.md) ·
   [decision](decisions/2026-12-20-foundations.md))
2. ✅ **Wizard, first version.** `agentsetup.py`, `templates/`, `README.md` written into this
   repo on 2026-12-20. Tested offline only. Not run for real. Not committed: see H11. Its
   tracking parts are superseded by phase 3.
3. 🔄 **Design: tracking model.** First design rejected by H. Replacement proposed: status,
   fields and type live on the issue; overview reads through. H confirmed on 2026-12-20
   that his account has issue statuses, types and fields. Later the same day the proposal
   hit a protection gap (an agent's token can delete what is on an issue), and H chose a
   self-hosted tracker instead, then put Orca's task list first and made self-hosting
   optional, and chose Linear.
   ([architecture §5](architecture.md#5-tracking-work-linear) ·
   decisions: [tracking model](decisions/2026-12-20-tracking-model.md),
   [self-hosted](decisions/2026-12-20-self-hosted-tracker.md),
   [Orca-native, Linear](decisions/2026-12-20-orca-native-tracker.md))
   - ✅ H13 answered: must work with Orca's task list; self-hosting optional
   - ✅ H14 answered: Linear, Free plan to start, one team to begin with
   - ✅ H set up (2026-12-20): team "AI Agents"; project "Lotus Wellness Center Website";
     Linear's GitHub integration connected to `lotus-workspace`
   - ✅ H connected Linear in Orca on the Mac and confirmed creating a task (2026-12-20).
     Earlier that day Orca had shown only GitHub and Jira; what fixed it was not reported
   - ✅ The team's pull request rules, settled 2026-12-20 after one round: draft opened sets
     In Progress; opened, or review activity, sets In Review; merged sets Done; ready for
     merge and closed without merging do nothing. H: "I'm happy with the rules as you
     defined them."
   - ✅ H3, H19 answered: Orca for attention, Linear for the record, six stages, no Linear
     key for agents
   - ⬜ H4, H16, H17 (names), H18 (label and sub-issue proposal), H20 answered
   - ⬜ Checks C22, C24, C26, C28. They need a sandbox Orca can reach. C23 and C25 apply
     only if agents are later given Linear access
   - C17–C21 apply only if a self-hosted tracker comes back into play
   - C1–C7 and C14–C15 apply only if we fall back to GitHub issues
   - ⬜ Stage mapping agreed (11 stages onto 7 statuses)
   - ⬜ Decision record updated from "proposed" to "decided"
4. ⏸ **Sandbox storage. Parked by H on 2026-12-20:** default location for now, move later.
   Researched: no supported way on Windows, two unsupported methods to try, NTFS only
   ([architecture §6](architecture.md#6-where-sandbox-disks-live-default-for-now)).
   - ⬜ When H comes back to it: try the two methods on the desktop (C10)
5. 🔄 **Design: what moves from `docs/` to tasks.** Analysis written.
   ([replacing-docs-with-tasks.md](replacing-docs-with-tasks.md))
   - ⬜ Redo the job-by-job table for Linear. It was written for GitHub issues: where a
     plan of record and a decision live in Linear has not been looked at
   - ⬜ H5, H6 answered
   - ⬜ Decision record written
6. 🔄 **Revise the wizard** to the agreed design. Outline written 2026-12-20 for H's review
   ([architecture §7](architecture.md#revised-outline)). No code changed.
   - ✅ H answered the outline's three questions: one sandbox per project with all its
     repos; no Issues permission; storage left at the default
   - ⬜ H says go on the code (H23). Before that, H commits the repo as it stands, so the
     revision shows up as a diff (H11)
   - ⬜ Then change the code: remove the `board` command, labels, the board-sync workflow,
     the `BOARD_TOKEN` step and the issue form; add the `machine` command, several repos
     per project, the working agreement and the guided Linear steps; rewrite `README.md`;
     remove the warning from `CLAUDE.md`; re-test offline
7. ⬜ **First project: lotus-workspace.** Run the wizard on the desktop, dry run first. Ruleset,
   sandbox, agent token, clone inside the sandbox, Claude sign-in, SSH, Orca target, smoke
   test. (C13)
8. ⬜ **Remote access.** Mac to desktop Orca to sandbox (C8). Phone. Fallback path if Orca's
   layering does not work.
9. ⬜ **lotus: first agent task.** Port the dev environment from `lotusdocker` into the
   sandbox, then rewrite `CLAUDE.md`, add `AGENTS.md`, and update the docs that describe the
   old two-repo sandbox flow. Open points:
   - one WordPress per worktree, or one shared
   - the `superpowers` plugin that `.claude/settings.json` enables is not present in a sandbox
   - whether the 12 role files in `.claude/agents/` still fit
10. ⬜ **lotus: second agent task.** CI. The repo has no build, lint or test tooling, so there is
    nothing to run yet; the task starts with deciding what to check.
11. ⬜ **Keeping it running.** Sandboxes after a Windows restart (C11). The nightly
    `git pull --ff-only` backup job. Token expiry reminders. An issues export if H6 is yes.
12. ⬜ **Later.**
    - Codex as a second agent
    - Local models
    - More projects
    - A GitHub organisation
    - Repos hosted outside GitHub

## Parked

Raised and deliberately not pursued. Listed so they are not rediscovered as new ideas.

- Extra structure from the other agent's brief, such as its 12 agent roles. H agreed on
  2026-12-20 that extras can be layered on later.
- `gh-dash`, a terminal dashboard that reads issues across repos. A possible overview tool
  if the browser views fall short.
