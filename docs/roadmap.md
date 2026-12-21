# Roadmap and to-do list

_Last updated: 2026-12-21 · Status: ✅ done · 🔄 in progress · ⬜ not started · ⏸ parked_

The single list of what is done, in progress and next. If a to-do is not here, it is not
tracked. Design detail lives in [architecture.md](architecture.md); reasons live in
[decisions/](decisions/README.md).

## Where we are

The tracker is chosen and working: Linear, connected to Orca on H's Mac (2026-12-20). The
tracking model is agreed and Linear's rules are set: Orca for attention, Linear for the
record. Sandbox storage stays in the default location for now.

The repo has a baseline commit, `70c3771`, and the revision on top of it, both made by
Claude at H's request and neither pushed. The revision is the wizard rewritten to the
agreed design, tested offline, plus everything decided on 2026-12-20.

H ran both dry runs on the desktop the same day. They passed: every read-only call worked
on Windows against real GitHub and `sbx` 0.57.0. H then settled two rules: agents merge
once he approves, and one issue is for one repo, with sub-issues for a feature that spans
repos. Both are in the working agreement, still uncommitted with the rest.

Later that day H answered the open questions: tags get a ruleset too (built into the
wizard), `ootz0rz/lotus` is retired, and the lotus overhaul is the agent's first task:
plan with H, then implement. The first-run brief is committed in H's `lotus-workspace`
clone as `552321b`, not pushed.

H also described the workflow he wants to end up with: agents that create tasks, pick them
up, review each other and merge on his acceptance
([project.md](project.md#the-workflow-h-wants-to-end-up-with)). One task from start to
merge is covered by what is built. Agents starting by themselves is not
([architecture §8](architecture.md#8-toward-agents-that-pick-up-work-themselves-open)).

Last that day: review by a second agent went into the working agreement, and the
dispatcher became a to-do for later (phase 12).

**The first real run, night of 2026-12-20.** H pushed both repos and ran `machine` and
`project` on the desktop. The automatic steps worked: the sandbox `lotus-workspace` exists,
has its token and its clone, and the working agreement is merged in the repo. Most by-hand
steps did not match Orca 1.4.315, and an agent could not read its own Linear issue until
three things were added by hand. H decided that agents read and control their issues
themselves, which reverses "agents hold no Linear key", and that the wizard offers all of
Orca's skills. H and Claude got each step working in chat.

Everything that run showed, and every change it called for, is in
[wizard-updates.md](wizard-updates.md).

**The update, 2026-12-21.** H approved a default setup check ("this version looks good")
and gave the go for the whole list. Claude worked through it the same night: the working
agreement, the wizard, the tests and the docs. Partway through H added a rule: an agent
that starts another agent starts it in an Orca terminal and closes it when done. What was
decided is in four records dated 2026-12-21 under [decisions/](decisions/README.md). **None of the new wizard steps has run against real GitHub, `sbx` or Orca**: they were tested against
stand-ins on Linux only (C40, C47). H then answered the open questions and said "commit it
all": both repos are committed, by Claude, and not pushed.

During that work H asked about running WordPress for several workspaces at once. He ruled
it a `lotus-workspace` question, not the wizard's. It is written up in that repo as
`docs/dev-environment-notes.md`, with the sandbox's measured disk sizes.

Next, in order:

1. H pushes both repos: `agentsetup` (two commits) and `lotus-workspace` (`8c7a330`).
2. On the desktop: `--dry-run project lotus-workspace`, then for real. Expect: the Linear
   host allowed again and recorded; a pull request that replaces the working agreement in
   `lotus-workspace`'s `AGENTS.md`; a note that the agent's token reaches `agentsetup`, recorded as
   deliberate; the step "Give the agent Linear access", already done by hand, to answer
   yes to.
   Then `machine`, for the skills.
3. The setup check: `uv run agentsetup.py check lotus-workspace`. The wizard tries to
   create the issue through Orca (C47). This is the first full pass through the loop that
   gets recorded.
4. H makes the first real Linear issue, pointing at `docs/first-run.md` (phase 9).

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
| H23 | ~~Answered 2026-12-20: "Commit as is, then start changes".~~ Say go on revising the wizard's code | — |
| H24 | ~~Done 2026-12-20: H said "Commit agent setup once done", and Claude committed the revision as the commit after `70c3771`. Not pushed. Both commits are authored as `Claude <noreply@anthropic.com>`.~~ Review the revised wizard and commit it | — |
| H25 | ~~Answered 2026-12-20: (a) agents merge once H approves; (b) one pull request per repo, each under its own sub-issue.~~ Two lines in the working agreement went beyond what was agreed ([decision](decisions/2026-12-20-merge-and-sub-issues.md)) | — |
| H26 | Should this repo follow its own rule: move the text of `CLAUDE.md` into an `AGENTS.md` and leave `CLAUDE.md` as a pointer? Not done, because the instruction was about project repos | Nothing; consistency |
| H27 | ~~Answered 2026-12-20: yes. The wizard adds a ruleset on all tags: no update, no deletion, nobody exempt; creation allowed ([decision](decisions/2026-12-20-tag-protection.md)).~~ Protect tags too? | — |
| H28 | ~~Answered 2026-12-20 ([decision](decisions/2026-12-20-lotus-first-run.md)). The brief is `docs/first-run.md` in `lotus-workspace`, commit `552321b`.~~ Read the draft first-run brief and answer its three questions | — |
| H29 | ~~Answered 2026-12-20: yes ([decision](decisions/2026-12-20-second-agent-review.md)).~~ Add review by a second agent to the working agreement? | — |
| H30 | ~~Answered 2026-12-21, sooner than planned and wider: agents get a key with Read and Write, limited to the team, and create follow-up issues themselves ([decision](decisions/2026-12-21-agents-read-linear.md)).~~ Give agents a Linear key so they can create tasks? | — |
| H31 | ~~Done 2026-12-20: both repos are pushed.~~ Push `lotus-workspace` | — |
| H32 | ~~Split up on 2026-12-21. Answered: the Linear key, what an agent may do in Linear, "Browser tab control", the summary table, branch clean-up (GitHub's), the setup check's text. The rest are H33 to H37.~~ Answer the questions in [wizard-updates.md §5](wizard-updates.md#5-open-questions-and-things-to-verify) | — |
| H33 | ~~Answered 2026-12-21: "why bother with the old name? no need for that". `linear-tickets` is out of the list; the seven left are all ticked.~~ Which skills should be ticked by default? | — |
| H34 | ~~Answered 2026-12-21: "yes ideally the wizard creates the task". Built: `orca linear create` on the computer the wizard runs on, with a fall-back to printed text. Not run against a real Orca (C47).~~ Should the wizard create the setup-check issue itself? | — |
| H35 | ~~Answered 2026-12-21: "yea it was on purpose for now, it's fine". Recorded in the project file; the wizard notes it and does not ask.~~ The agent's token for `lotus-workspace` also covers `agentsetup`. Deliberate? | — |
| H36 | Turn off "Link commits to issues" on Linear's GitHub page? Then only a pull request can move an issue, and C29 goes away | Nothing urgent |
| H37 | Three screens Claude has not seen, so the wizard describes them loosely: Orca's Remote hosts → This computer → Manage; Orca's Settings → Integrations → Linear with a host chosen; the dialog that makes a workspace from an issue. A screenshot of each, next time H is there | Sharper by-hand steps |
| H39 | ~~Answered 2026-12-21: "yes ideally". Added, as the fifth of nine.~~ A ninth thing to tick in the setup check: the reviewer ran in its own Orca terminal and it was closed afterwards | — |
| H40 | Give `agentsetup` the two rulesets the wizard gives a project repo? An agent's token reaches it now, on purpose, and it has none: an agent could rewrite or delete its history, which is the one thing H set out to prevent. One `gh api` call each, or Claude adds a small command to the wizard | Nothing blocked; H's protection goal |
| H38 | ~~Done 2026-12-21: "commit it all". Two commits in `agentsetup`, by Claude: the update, then `projects/` and `machines/` by themselves. H asked whether progress should move out of the project file and decided "No need to move progress, it's fine as is". Not pushed.~~ Commit the update of 2026-12-21 | — |
| H2 | ~~Superseded: tasks are in Linear.~~ Is the issue-carries-everything design on GitHub the one to go with? | — |
| H3 | ~~Answered: it does not show in Linear. Orca's "Needs You" is the signal.~~ How should "this needs me" show? | — |
| H4 | Which of the earlier fields still matter (Priority, Effort, dates, Risk, Complexity, Approval, Agent role, Agent session), and how they map onto Linear (C26) | Phase 3 |
| H5 | Which way to go on moving `docs/` onto tasks: A, B or C? ([analysis](replacing-docs-with-tasks.md#options)) | Phase 5 |
| H6 | Is a nightly one-way export of issues to a place agents cannot reach acceptable as a backup? It is a copy, but nothing reads from it | Phases 5, 11 |
| H7 | Should agents get their own GitHub identity? More rests on it than attribution: without one, an agent cannot request H's review, H cannot approve its pull requests on GitHub, a rule requiring approval before a merge cannot be used, and neither GitHub nor Linear notifies H about what an agent does. Until then, H's approval is given in the agent's session and only the working agreement holds the agent to it | Phases 3, 6 |
| H8 | Should this repo's to-dos move from this file into issues on the `agentsetup` GitHub repo, once the status scheme is agreed? | This file |
| H9 | Add the other agent's architecture brief to this repo under `docs/reference/`? Today it exists only as a chat attachment | Nothing; context |
| H10 | ~~No longer needed: `README.md` was rewritten with the wizard on 2026-12-20.~~ Add a "superseded" banner to `README.md`? | — |
| H17 | Six stages are agreed. Still open: the names. Proposed: keep Linear's own, with Todo meaning "ready for an agent" ([architecture §5](architecture.md#stages-and-what-an-agent-may-do-in-linear)) | Phase 3 |
| H18 | ~~Answered: a project has at least one repo and may have several; a feature that spans repos is a parent issue with one sub-issue per repo (2026-12-20).~~ Still to agree: a label for the repo, and whether to switch on Linear's auto-close for parent issues | Phase 3 |
| H19 | ~~Answered: nothing to start with.~~ What may an agent do in Linear? An app identity with file-and-comment rights stays a later option | — |
| H20 | ~~Answered: yes. All task management is in Linear.~~ | — |
| H14 | ~~Answered: Linear.~~ Which tracker? | — |
| H21 | Auto-close stale issues is on for the team: untouched for 6 months sets Canceled. It skips issues in an unfinished project. Leave it, or switch it off so nothing in the record changes by itself? | Phase 3 |
| H16 | Is it acceptable that tasks live on a hosted service, with Linear's 30-day restore as the only built-in fallback? If not, do you want an export or backup added? | Phase 3, 11 |
| H15 | ~~Settled: Orca stays the launcher.~~ Should the tracker also start agents when a task is assigned? | — |
| H13 | ~~Answered: self-hosted.~~ Which route for the task system: stay on GitHub with agents read-only on issues, or self-host a tracker with per-action roles? If the second, which candidate to try first ([analysis](replacing-docs-with-tasks.md#route-2-a-self-hosted-tracker)) | Phases 3, 5, 6. Decide this before H2–H4 |
| H12 | ~~Superseded by H19 and H20.~~ Should agents have read-only access to issues, and write only through git and pull requests? Proposed 2026-12-20 as the answer to the protection gap ([analysis](replacing-docs-with-tasks.md#variant-agents-read-issues-and-write-only-to-git)) | Phases 3, 5, 6 |
| H11 | ~~Done 2026-12-20: commit `70c3771`, made by Claude on H's instruction "Commit as is". Not pushed.~~ Review and commit what is in this repo | — |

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
| C13 | The wizard works on real GitHub, real `sbx`, and Windows. **Done for the version of 2026-12-20:** H ran `machine` and `project` for real; every automatic step worked ([what ran](wizard-updates.md#1-what-ran-and-how-it-went)). The steps added on 2026-12-21 are C40 | — |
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
| C27 | ~~No longer needed: one issue has one pull request (H, 2026-12-20).~~ Two pull requests in two repos, both naming the same Linear issue | — |
| C22 | ~~Answered 2026-12-20 to 21: a sandbox's `orca linear` uses the sandbox's own connection. `orca host list --json` there shows one host. With a key that has Read and Write, an agent read its issue.~~ Still not tried: a key without Write (now C23 alone), and the desktop's Orca creating an issue from the command line (H34) | — |
| C23 | With that limited key: the agent is refused when it tries to change or delete an existing issue. Then, with Write added: what it can destroy and whether H can restore it | Phase 3 |
| C24 | Linear's GitHub integration moves an issue when the agent's pull request opens and merges, without the agent's key having Write | Phase 3 |
| C25 | Whether an agent installed as a Linear app (its own name, no seat) can be used from Orca instead of a personal key, or has to talk to Linear directly. This is what would make Linear notify H about an agent's comment | Phase 3 |
| C28 | With an agent running in a sandbox: when it stops for a question, does Orca's "Needs You" show on the Mac and reach the phone? Not reported from the first run | The setup check, third thing to tick. From the Mac: phase 8 |
| C26 | Whether Linear has custom fields, and how H's field list would map if not | Phase 3 |
| C31 | ~~Done 2026-12-20: `sbx exec NAME -- bash -lc '...'` with the long one-line script, `gh repo clone` inside the sandbox, `sbx create` and `sbx setup ssh` all worked on Windows.~~ | — |
| C32 | ~~Confirmed 2026-12-21: H pasted `sbx secret ls`. It lists the sandbox's own `github` secret and a global `anthropic` one, and no global `github`.~~ Whether H's desktop has a global GitHub secret in `sbx` | — |
| C33 | Whether a sandbox's own GitHub token is kept when the sandbox is removed and created again under the same name | First rebuild of a sandbox |
| C34 | ~~Seen 2026-12-20: the agent quoted `AGENTS.md` and followed it, to the point of not writing to Linear because the old wording forbade it.~~ An agent in a sandbox has the working agreement loaded | — |
| C35 | Orca's task list shows Linear sub-issues, and a worktree can be made from one | When the first parent issue with sub-issues exists |
| C36 | With its token (Contents and Pull requests), an agent can merge its own pull request once told it is approved, and Linear then shows Done. Not reported from the first run | The setup check, seventh thing to tick |
| C37 | **Half done:** GitHub accepted the tag ruleset as the wizard sends it (2026-12-20). Still to try: it refuses a moved and a deleted tag and allows a new one | H, by hand, on a throwaway tag: `git push --force origin <tag>` after moving it, then `git push --delete origin <tag>`. Not something to ask an agent to test |
| C38 | Orca's bots and automations: are they in H's Orca version; what Linear and GitHub access do they need; do events pass through an Orca cloud service; can a bot start a worker inside an `sbx` sandbox; can a `bot:` label on a Linear issue be the "pick this up" signal | Phase 12. Read Orca's own docs first, then try on a throwaway issue |
| C39 | An agent in a sandbox does the second-agent review: it can start a fresh subagent or session there, the reviewer re-runs the checks, and the pull request shows what it found. Not reported from the first run | The setup check, fourth thing to tick |
| C40 | **The wizard's steps added on 2026-12-21, on real tools.** Each was tested against stand-ins only: `sbx skills ls` and `sbx skills add` driven by the wizard; the tick-box prompts in a Windows terminal; switching on "delete branch on merge" through the API (H's own `gh repo edit` worked); the question put to the sandbox about this repo (`sbx exec NAME -- bash -lc 'gh repo view ...'`); allowing a host that is already allowed; copying the issue text to the Windows clipboard; the new `check` command | H's next `--dry-run project`, then the real one, then `machine` |
| C41 | The names of Orca's skills, and the layout of `sbx skills ls`. The wizard's seven names come from third-party listings of Orca's repo; only `orca-linear` is confirmed. The wizard reads the listing loosely and also looks in the store's folder | H: paste `sbx skills ls` after `machine` has run, and say which names `sbx` refused |
| C42 | What happens to a task's workspace and worktree in the sandbox after its pull request merges, and whether an agent can remove its own. Each stays under `/home/agent/orca/workspaces/` | After the setup check: look at the merged task in Orca |
| C43 | GitHub deletes the branch when the **agent** merges, as it does when H merges in the browser | The setup check, last thing to tick |
| C44 | Other Linear hosts a sandbox needs, for example for attachments | `sbx policy log` after an agent has read an issue with an attachment |
| C45 | The `gho_` value in the sandbox's `GH_TOKEN` is worthless outside it. Everything seen fits that; the one direct test has not been made | Only if H wants it proved. It means handling the value, so not through an agent or a chat |
| C46 | An agent in a sandbox starts another agent in an Orca terminal, gives it a brief, reads its answer, and closes the terminal with `orca terminal close --terminal <handle> --tab`. Whether `--tab` is right and how it takes the handle; whether "active" or a path names the worktree | The setup check's review step. Ask the agent which commands it ran |
| C47 | **The wizard creating the setup-check issue through Orca's command line, on the desktop.** Not run against a real Orca. To see: `orca` is on PATH there; it runs from Python when it is a `.cmd` file; the desktop's Orca has a Linear connection; `--state Todo` and `--project` with the exact name are accepted; the output holds the issue's id and link. If any of these fails the wizard prints the text for H to paste, and says what Orca answered | H's first `check`. Paste what the wizard prints if it does not say "Created" |

## Phases

1. ✅ **Requirements and first design pass.** Hardware, goals, hard requirements, the other
   agent's brief reviewed. ([project.md](project.md) ·
   [decision](decisions/2026-12-20-foundations.md))
2. ✅ **Wizard, first version.** `agentsetup.py`, `templates/`, `README.md` written into this
   repo on 2026-12-20. Tested offline only. Never run for real. Kept as commit `70c3771`.
   Its tracking parts were superseded by phase 3 and removed in phase 6.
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
   - ✅ H20 answered: all task management is in Linear
   - ⬜ H4, H16, H17 (names), H18 (label and sub-issue proposal), H21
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
6. ✅ **Revise the wizard** to the agreed design.
   ([architecture §7](architecture.md#revised-outline) ·
   [decision](decisions/2026-12-20-wizard-revision.md))
   - ✅ H answered the outline's questions: one sandbox per project with all its repos; no
     Issues permission; storage left at the default; the working agreement in `AGENTS.md`
     with `CLAUDE.md` as a pointer
   - ✅ H said go (H23). Baseline committed first as `70c3771` (H11)
   - ✅ Code changed 2026-12-20: the `board` command, labels, the board-sync workflow, the
     `BOARD_TOKEN` step and the issue form are gone; added the `machine` command, several
     repos per project, the working agreement, the guided Linear steps and the end-to-end
     check. `README.md` rewritten. `templates/board-sync.yml` and `templates/task.yml`
     deleted
   - ✅ `sbx` commands checked against Docker's current CLI reference. Three things changed
     as a result: `--` before the command in `sbx exec`, the sandbox name rules, and a check
     for a global GitHub secret
   - ✅ Tested offline against stand-ins: 61 unit checks, 102 scenario checks, and one full
     interactive session in a terminal
   - ✅ H answered H25, H27 and H29 the same day. Added on those answers: merge after
     approval, one issue per repo, a ruleset on tags, review by a second agent. Offline
     tests after the last change: 68 unit checks, 108 scenario checks
   - ✅ Committed by Claude at H's request (H24). Not pushed
   - ⬜ Not done and not possible offline: a run against real GitHub, real `sbx`, Windows
     (C13, C31). That is phase 7
7. 🔄 **First project: lotus-workspace.** On the desktop: `machine` first, then `project`,
   each with `--dry-run` before the real run. Ruleset, the pull request with the working
   agreement, sandbox, agent token, clone inside the sandbox, Claude sign-in, SSH, Orca
   target, the Linear checks, the end-to-end check. (C13, C22, C24, C28, C31–C36)
   - ✅ Both dry runs passed on the desktop, 2026-12-20
     ([facts](facts.md#the-wizard-on-hs-desktop))
   - ✅ The revision is committed (H24), so the run is of committed code
   - ✅ `machine` run for real, 2026-12-20
   - ✅ `project` run for real, 2026-12-20 to 21: the summary table reads done for every
     step ([what ran](wizard-updates.md#1-what-ran-and-how-it-went)). Both rulesets were
     created and pull request 1 is merged
   - ✅ The wizard, the working agreement and the docs updated from
     [wizard-updates.md](wizard-updates.md), 2026-12-21. Tested offline; committed, not pushed
   - ⬜ Re-run `project` and `machine` on the desktop with the update (C40, C41)
   - ⬜ The setup check, run and recorded: `uv run agentsetup.py check lotus-workspace`
     (C28, C36, C39, C43). Which stages of the first run's end-to-end check passed was
     never recorded; this replaces it
   - `lotus-workspace` already has a `CLAUDE.md`. The wizard adds the pointer block under
     its heading and leaves the rest. Moving that text into `AGENTS.md` is phase 9
8. ⬜ **Remote access.** Mac to desktop Orca to sandbox (C8). Phone. Fallback path if Orca's
   layering does not work.
9. 🔄 **lotus: the overhaul, started by a first-run brief.** H, 2026-12-20: "lotus-workspace
   needs to have its stuff overhauled, but I'm ok with having some sort of first-run.md doc
   in there that we write, that I can then point the agent to". The repo's docs describe a
   retired setup: the `lotusdocker` container, two repos, `sandbox pull`, commits straight
   to `main`.
   - ✅ Brief written and revised to H's answers: the first task is look and try, agree a
     plan with H, then carry it out ([decision](decisions/2026-12-20-lotus-first-run.md))
   - ✅ Committed to H's `lotus-workspace` clone as `docs/first-run.md`, `552321b`
   - ✅ Pushed by H, 2026-12-20
   - ✅ Corrected 2026-12-21: the agent reads its Linear issue
     itself, and may create the extra issues once H agrees to a split
   - ✅ `docs/dev-environment-notes.md` written there, 2026-12-21: several
     WordPress sites at once, the sandbox's disks (20 GB, and 9.8 GB for Docker), options,
     what to measure
   - ✅ Both committed in H's clone as `8c7a330`, by Claude at H's request
   - ⬜ H pushes it, so agents see them
   - ⬜ After phase 7: H makes the first Linear issue, with a description that says to
     start from `docs/first-run.md`, and starts an agent on it from Orca
   - Open points the brief hands to the agent to investigate: one WordPress per worktree or
     one shared; the `superpowers` plugin and the two skills the phase workflow uses; whether
     the 12 role files in `.claude/agents/` still fit
10. ⬜ **lotus: second agent task.** CI. The repo has no build, lint or test tooling, so there is
    nothing to run yet; the task starts with deciding what to check.
11. ⬜ **Keeping it running.** Sandboxes after a Windows restart (C11). The nightly
    `git pull --ff-only` backup job. Token expiry reminders. An issues export if H6 is yes.
12. ⬜ **Agents that pick up work themselves.** The distance between what is built and
    the workflow H wants
    ([architecture §8](architecture.md#8-toward-agents-that-pick-up-work-themselves-open)).
    H, 2026-12-20: "Dispatcher well add as a to-do item for later."
    - ✅ Review by a second agent: in the working agreement since 2026-12-20 (C39 to see
      it work)
    - ⬜ **To do, later: a dispatcher**, so that agents pick tasks up without H starting
      each one. First candidate: Orca's bots. Read Orca's own docs, then try one on a
      throwaway issue (C38)
    - ✅ Agents can create tasks: follow-up issues, through the key they got on 2026-12-21
      ([decision](decisions/2026-12-21-agents-read-linear.md)). Not yet seen done
    - ⬜ How H accepts work when no session is waiting on him
13. ⬜ **Later.**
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
