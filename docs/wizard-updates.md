# Wizard updates after the first real run

_Written 2026-12-21. **Worked through the same night, after H's go**: see
[section 10](#10-what-was-done-on-2026-12-21) for what was built, what was left out and
what is still untested. Sections 1 to 9 are kept as written, with a mark on each item._

H ran `machine` and `project` for real on the desktop on the night of 2026-12-20, for
`lotus-workspace`. The automatic steps worked. Most of the by-hand steps did not match what
was on screen, and the design had one hole: an agent could not read its own task. H and
Claude got each step working by hand, in chat. This document is the record of that, and the
list of what has to change so the next run does not need the chat.

H, 2026-12-21: "Let's write out all the updates needed for the wizard into a roadmap
document first before you do anything else, so we don't lose context."

How to read the evidence column: **Seen** is H's screen, a paste from H, or a file on the
desktop. **Docs** is the vendor's own page, read that night. **Report** is a third party.
**Not confirmed** is what it says.

## 1. What ran and how it went

Setup: Windows desktop `pcseidon`, `sbx` 0.57.0, Orca 1.4.315, Claude Code 2.1.353.

| Step | Result | Evidence |
|---|---|---|
| `machine`: `sbx` version, global-secret check, `sbx setup ssh` | Worked | Seen: `machines/pcseidon.toml` |
| `machine`: pair Orca on other devices | H marked it done. The wizard's labels were wrong for this Orca version | Seen: "pcseidon · Shared · 1 link" |
| `project`: repo check, questions, project file | Worked | Seen: `projects/lotus-workspace.toml` |
| `project`: two rulesets | Worked. GitHub accepted both, the tag one included (`target: tag`, `~ALL`, rules `update` and `deletion`). That they then refuse a moved or deleted tag is not yet tried (V1) | Seen: the wizard's summary table |
| `project`: pull request with `AGENTS.md`, `CLAUDE.md` pointer, PR template | Opened and merged: `ootz0rz/lotus-workspace` pull request 1 | Seen: summary table |
| `project`: create the sandbox | Worked: `lotus-workspace`, 8 cores, 16g asked for and 15 GiB seen inside, 20 GB root disk, no host folder | Seen: summary table, the agent's `env.md`, `findmnt` (V2) |
| `project`: agent token into `sbx` | Worked. Expires about 2027-03-20. `gh` in the sandbox is signed in as `ootz0rz` through a `GH_TOKEN` variable. **The token H made covers `agentsetup` as well as `lotus-workspace`** (Q10) | Seen: summary table, `env.md`, H's tests of 2026-12-21 |
| `project`: clone inside the sandbox, git identity | Worked. So `sbx exec NAME -- bash -lc '...'` works from Windows | Seen: project file, `env.md` |
| Claude sign-in; SSH check | Done by H | Seen: project file |
| Add the sandbox to Orca | Done, after finding the real labels (section 6) | Seen: screenshots |
| Linear checks | H marked it done. The wizard pointed at the wrong place for the repo list | Seen: screenshots |
| End-to-end check | First attempt failed: the agent could not read its issue. H marked the step done on 2026-12-21 after the fixes. Which of its stages were seen to pass has not been recorded (V7) | Seen: the agent's reply; summary table |
| The agent loads the working agreement | Worked: it quoted `AGENTS.md` and followed it | Seen: the agent's reply |
| Branch from a Linear issue | Worked: `ootz0rz/feature/ai-2--this-is-a-test-issue` | Seen |
| The agent reads its issue by itself | Worked once three things were added: a Linear connection on the sandbox's Orca, `api.linear.app` allowed, the `orca-linear` skill in `sbx`'s store | Seen: H's report; `env.md` |
| What the sandbox's `orca` can reach | Only itself: `orca host list --json` returned one host, "this machine" | Seen: H's paste |

## 2. What H decided during the run

- "Don't just edit yet, it isn't connecting. This is untested. Let's get it working between
  us first." So: no file changes until the flow works; fixes are collected here.
- On pasting an issue's text to the agent by hand: "I want the agent to be able to read the
  issue and control it, by itself." **This reverses the earlier starting point that agents
  hold no Linear key.**
- On the network block: "Yes it was blocked. This is something else we need to add to
  instructions in wizard."
- "I still want to be able to add the orca skill to my sandbox though".
- The Linear key for the sandbox: "AI Team, read/write only". So: one key, limited to the
  "AI Agents" team, with Read and Write.
- What an agent may do in Linear: "Agreed with what you said", to this proposal. **May:**
  read its issue and comments, comment on it, set its status where no pull request event
  does, create follow-up issues. **May not:** delete or archive anything, edit issues it
  did not create, rewrite a description H wrote.
- "Browser tab control" on the sandbox's host entry: "On". Claude had suggested off. Agents
  in the sandbox can therefore use Orca's browser tabs.
- "Can agents clean up their branches after merge too". Taken as a request: W13, T6, V9.
- On which Orca skills to install: "I think given that skills only enable easier discovery
  and usage is always possible anyways, let's add all the skills I and you listed. The
  wizard should give a full explaination of what each does so the user can always
  pick/choose what they want."

## 3. Why the run went wrong where it did

1. **Labels copied from docs.** Every Orca label in the wizard came from Docker's or Orca's
   docs pages. Three were out of date for Orca 1.4.315, and Claude then got two more wrong
   from release notes. The only labels that held were the ones read off H's screen.
2. **An untested assumption in the design.** The working agreement said the issue's
   description is the brief and that Orca hands it over. Orca hands over the issue's id and
   link. This was roadmap check C22, known to be untested, and the end-to-end check was the
   first time it was tried.
3. **Linear access needs three separate things**, none of which the wizard knew about: a
   connection per Orca host, a network allowance, and a skill that can only be installed
   from outside the sandbox.

## 4. Updates needed

Marks, added 2026-12-21: ✅ done, tested offline only · ⬜ still to do ·
✖ not done, by H's decision.

### 4.1 The wizard (`agentsetup.py`)

| # | Change | Why, and what is known |
|---|---|---|
| W1 ✅ | **`machine`: install Orca's skills into `sbx`'s shared store.** A checklist, every skill with a full explanation, the user picks (H). Command: `sbx skills add https://github.com/stablyai/orca --skill NAME --skill NAME`. Check `sbx skills ls` first and skip what is there. Record the choice in `machines/<host>.toml`. Skill list and explanations: section 7 | Orca's own install button fails in a sandbox: "Orca can't write to ~/.claude/skills". That folder is `sbx`'s shared skills store, mounted read-only (Seen: `touch` gave "Read-only file system"; Docs). The store is per computer, shared by every sandbox, and survives a sandbox being removed (Docs). The wizard text should say the button's error is expected |
| W2 ✅ | **`project`: allow Linear's API from the sandbox.** Put `api.linear.app` into the project's `network_allow` by default, so it is applied and re-applied on a rebuild | The connection is made from inside the sandbox and was blocked until `sbx policy allow network --sandbox lotus-workspace api.linear.app` (Seen). H added the rule by hand; it is not in `projects/lotus-workspace.toml`, so a rebuild would lose it |
| W3 ✅ | **`project`: new by-hand step, "Give the agent Linear access".** Create a key in Linear (Settings → Account → Security & access → Personal API keys), named for the project, limited to the project's team. Then connect it in Orca for the sandbox host. The wizard never sees the key. Comes after the Orca host step and after W2. Its progress is lost with the sandbox, so it joins the steps that are redone on a rebuild | A Linear connection belongs to one Orca host (Docs: Orca CLI reference). The desktop's connection does not reach the sandbox. Recommend what H chose: Read and Write, limited to the project's team. The exact Orca labels: Q8 |
| W4 ✅ | **`project`: rewrite "Add the sandbox to Orca"** with the labels in section 6, and add the sub-step that was missing: add each repo as a project on that host. Explain "Browser tab control" and let the user choose; it is on by default and H keeps it on | The wizard said "Settings -> SSH -> Add Target" and "Test, then Save". Neither exists in 1.4.315 (Seen) |
| W5 ✅ | **`machine`: rewrite the Orca pairing step** with the labels in section 6 | Same cause. The labels inside "Manage" have not been seen (Q8) |
| W6 ✅ | **`project`: rewrite the Linear check.** The repo list is not in Linear; it is in the Linear app's installation on GitHub. In Linear, what to look for is "GitHub issue sync: No repositories linked" and a branch format that contains `{{identifier}}` | Seen: H's screenshots of Linear's GitHub page |
| W7 ✅ | _Built as the default setup check H approved instead: section 10._ **`project`: rewrite the end-to-end check** to the flow that worked: create a workspace from the issue on the sandbox host; the agent reads the issue itself with `orca linear issue --current --full`; then the pull request stages. Add: run `orca host list --json` in the sandbox and expect one host | Seen |
| W8 ✅ | **Yes/no prompts must wait for Enter**, or "Is this done?" must default to no | A yes/no prompt submits on the key itself. A stray Enter then answers the next prompt with its default, and the default for "Is this done?" is yes. Found in testing |
| W9 ✅ | **Every by-hand step names the tool version its labels were seen on**, and says to send a screenshot or stop if the screen differs | Reason 1 in section 3 |
| W10 ✅ | **Troubleshooting text for the network**: a blocked request returns 403 with "Approval required for HOST:443"; `sbx policy log` shows it; `sbx policy allow network --sandbox NAME HOST` allows it | Seen: `env.md`, H's run |
| W11 ✅ | **`status`: show the skills in the store and whether the Linear step is done** | So the state can be seen without re-running |
| W14 ✅ | _Built as a warning with a question, not a stop: H's own token covers the repo, on purpose (H)._ **`project`: after the clone, check from inside the sandbox that this repo, `agentsetup`, cannot be seen**, and stop with a clear warning if it can: `sbx exec NAME -- gh repo view OWNER/agentsetup` must fail. Take the repo's name from this folder's own git remote | The wizard asks for a token limited to the project's repos and cannot see what was ticked on GitHub. On the first run the token also covered `agentsetup` (Seen), the one repo the design says no agent may reach |
| W13 ✅ | **`project`: have GitHub delete a branch when its pull request is merged.** One setting per repo, "Automatically delete head branches", set through the API (`delete_branch_on_merge`). ~~Proposed, not yet agreed.~~ Agreed by H, 2026-12-21: "it should probably just do it for user if they want it" | H asked whether agents can clean up their branches. This does the GitHub half with no agent involved, so a forgotten branch cannot pile up. An agent's token could also delete its branch: it has Contents, read and write, and only the default branch and tags are protected |
| W12 ✖ | _Not built. `sbx create` has no size flag, and H ruled the need `lotus-workspace`'s, not the wizard's. Written up in that repo._ **Consider: ask for the sandbox's disk size at creation** | The default root disk is 20 GB (Seen). A WordPress stack plus images may need more. `sbx` sets sizes at creation only (Docs, earlier) |

### 4.2 The working agreement and templates

| # | Change | Why |
|---|---|---|
| T1 ✅ | **"Your task": the agent has Linear access through Orca.** It reads its issue with `orca linear issue --current --full`. Remove "You have no access to Linear" and "You do not move, edit or comment on issues" | H's decision. The agent obeyed the old wording: it wrote in `env.md` that it could write to Linear and did not, because `AGENTS.md` forbids it |
| T2 ✅ | **Say what the agent may do in Linear, and what it may not.** Agreed by H, 2026-12-21: read its issue and comments; comment on it; set its status where no pull request event does; create follow-up issues instead of only listing them. Not: delete or archive anything, edit issues it did not create, rewrite a description H wrote | "Read the issue and control it" needs limits written down. In Linear the agent acts as H (Seen: `env.md`), so nothing in Linear tells the two apart |
| T3 ✅ | **"Follow-up work": create the issues** (agreed with T2). This is the first piece of "it or I then create a set of tasks" | H's target workflow |
| T4 ✅ | _Settled by H's instruction of 2026-12-21, before orchestration was tried: any agent an agent starts is a terminal agent in Orca, closed when done. Section 10._ **Second-agent review: mention a separate Orca session as the reviewer**, once the orchestration skill has been tried | It may be a better reviewer than a subagent of the author. Not tried |
| T6 ✖ | _Dropped by H: GitHub is responsible for branch clean-up, the agent is told to leave it._ **"Approval and merging": after merging, check the branch is gone on GitHub and delete it if not.** Say what happens to the workspace in Orca once V9 is known | H's request. Belt and braces with W13 |
| T5 ⬜ | **After T1–T3, re-run `project`.** The wizard opens a pull request that replaces the marked section in `lotus-workspace`'s `AGENTS.md` | The old agreement is already merged there |

### 4.3 Docs in this repo

| # | Change |
|---|---|
| D1 ✅ | `facts.md`: everything in sections 1, 6, 7 and 8 marked Seen or Docs |
| D2 ✅ | `architecture.md`: §2 what an agent can reach (now also a Linear key, inside the sandbox); §5 the Linear model (agents read and update their own issue); §7 the wizard's steps; §8 the comparison with H's target workflow (agents can now read tasks themselves) |
| D3 ✅ | Decision records: agents get Linear access (with a pointer line on the tracker record it changes); Orca skills go into `sbx`'s store and all are offered; by-hand labels come only from a screen or a current vendor page |
| D4 ✅ | `roadmap.md`: close the checks this run answered (C13 mostly, C22, C31, C32, C34, part of C38), add the new ones (section 5), update the H list |
| D5 ✅ | `README.md`: the new steps, a section on the Linear key beside the one on the GitHub token, the skills |
| D6 ✅ | `CLAUDE.md`: add the rule from reason 1; remove "The wizard has not been run for real" once the end-to-end check passes |

### 4.4 `lotus-workspace`

| # | Change |
|---|---|
| L1 ✅ | _Corrected in H's clone, commit `8c7a330`; also "H makes the extra issues; you cannot"._ `docs/first-run.md` says "You have no access to Linear itself". Now wrong. Fix in the overhaul's first pull request, or sooner by H |
| L2 ⬜ | `AGENTS.md` there carries the old working agreement. Fixed by T5 |
| L3 ⬜ | `env.md` (the test issue's file) says the git workspace mode is "direct (… the host tree is mounted in)". That is wrong: the repo is on the sandbox's own disk and no host folder is mounted (V2). Correct the line, in that pull request if it is still open, otherwise in the overhaul |
| L4 ✅ | _Written up in that repo as `docs/dev-environment-notes.md`, commit `8c7a330`._ For the overhaul: no PHP, MySQL, WP-CLI, Node or compiler in the sandbox; Docker is there; ports reach the desktop only through `sbx port publish`; the `orca-per-workspace-env` skill is about one runtime per workspace, which is the "one WordPress per worktree" question |

## 5. Open questions and things to verify

_2026-12-21: what is still open here now lives in the roadmap. Q4 is H33, Q5 is H36, Q6 is
C28, Q8 is H37, Q9 is replaced by the setup check, Q10 is H35. H33 and H35 have since been
answered. V1 is C37, V4 and V8 are
C41, V5 was seen once, V6 is C44, V7 is the setup check, V9 is C42._

**For H**

| # | Question |
|---|---|
| Q1 | ~~Answered 2026-12-21: the "AI Agents" team, Read and Write.~~ The Linear key's permissions and team |
| Q2 | ~~Answered 2026-12-21: agreed as proposed (T2).~~ What an agent may do in Linear |
| Q3 | ~~Answered 2026-12-21: on.~~ "Browser tab control" on the sandbox's host entry |
| Q4 | Should the wizard tick every skill by default, including `linear-tickets`, which is only an old name for `orca-linear`? |
| Q5 | Turn off "Link commits to issues" in Linear? Then only a pull request can move an issue |
| Q6 | When the first agent stopped and asked its question, did Orca show "Needs You"? (roadmap C28) |
| Q7 | ~~Done 2026-12-21: every step reads done; "Extra network access" skipped.~~ The wizard's summary table |
| Q10 | The agent's token covers `agentsetup` too. Deliberate? This repo holds the wizard and the working agreement, and it has no rulesets, so an agent that can push to it can change its own rules or rewrite its history. If not deliberate: edit the token at `https://github.com/settings/personal-access-tokens` and take `agentsetup` out of its repository access; nothing in `sbx` needs changing. If deliberate: say what agents should do here, protect the repo first, and the rule in `README.md` and `architecture.md` §2 changes |
| Q9 | You marked the end-to-end check done. Which stages did you see: draft pull request and In Progress; the second agent's review written into the pull request; ready and In Review; your approval, the agent's merge, Done; "Needs You"; the same from the Mac and the phone? |
| Q8 | Three screens Claude has not seen: Remote hosts → This computer → Manage; Settings → Integrations → Linear with a host chosen; the Create workspace dialog |

**To verify before or while coding**

| # | Check | How |
|---|---|---|
| V1 | ~~Both rulesets exist (summary table, 2026-12-21).~~ Still to try: the tag one refuses a moved and a deleted tag, and allows a new one (roadmap C37) | Make a throwaway tag, then try `git push --force origin TAG` after moving it, and `git push --delete origin TAG` |
| V2 | ~~Checked 2026-12-21: `findmnt` shows the repo's folder on `/`, the sandbox's own overlay disk. No host folder is mounted.~~ No host folder is mounted in the sandbox | `ssh lotus-workspace.sbx "findmnt -T /home/agent/workspace/lotus-workspace"` |
| V3 | ~~Checked 2026-12-21, as far as it can be without handling the token.~~ What `GH_TOKEN` inside the sandbox is: 40 characters, starting `gho_`, so not the token H made (`github_pat_…`). What the sandbox can reach is exactly what H's token covers: `gh repo view` worked for `agentsetup`, which H had added to the token, and was refused for `ootz0rz/news` and `ootz0rz/HAlocal`. So the proxy supplies H's fine-grained token and the `gho_` value is, as far as can be told, a stand-in. `sbx secret ls` shows only "(stored)" for it, no prefix. Not tried: using the `gho_` string from outside the sandbox, which is the one test that would prove it is worthless there | — |
| V4 | The exact skill names behind Orca's four install buttons | Read the `skills/` folder of Orca's repo, or install one on the desktop and look in `%USERPROFILE%\\.claude\\skills` |
| V5 | A newly added skill shows in a running sandbox without a restart | It did for `orca-linear` (Seen). `sbx`'s own message says "after their next start". Try once more with W1 |
| V6 | Other Linear hosts the sandbox needs, for example for attachments | `sbx policy log` after an agent has read an issue with an attachment |
| V7 | The rest of the loop: draft pull request and In Progress, second-agent review, ready and In Review, H's approval, merge, Done (roadmap C36, C39) | Finish the end-to-end check |
| V9 | What happens to a task's workspace and worktree in the sandbox after its pull request is merged, and whether an agent can remove its own. Each one stays under `/home/agent/orca/workspaces/` on a 20 GB disk | Look at a merged task's workspace in Orca; try removing it from Orca's sidebar; ask an agent with the `orca-cli` skill whether it can |
| V8 | The lowest `sbx` version that has `sbx skills` | Docker's release notes. A kit's notes say the store has been read-only by default since 0.43.0 (Report) |

## 6. Labels as seen in Orca 1.4.315 on Windows

All Seen, from H's screenshots, 2026-12-20.

**Settings sidebar.** General, Plugins. _Agents:_ Agents, AI Provider Accounts, Bots, Chat &
voice, Orchestration, Automations, Browser & computer use, Skills & MCP. _Connections:_
Remote hosts, Mobile, Integrations, Sharing. _Workspace:_ Workspaces & input, Terminal, Git &
review. _App:_ Appearance, Notifications, Keyboard shortcuts, Privacy & security,
Experimental. _Projects._ Also Usage & accounts, Project Settings.

**Settings → Remote hosts.**

- _Remote Orca servers._ "This computer": `pcseidon`, "Shared · 1 link", button **Manage**.
  "Servers": button **Add server**.
- _WSL hosts._ **Add WSL distro**; a switch "WSL distros as hosts".
- _SSH hosts._ Buttons **Sync ~/.ssh/config** and **Add host**. Empty state: "No SSH targets
  configured." The `*.sbx` wildcard that `sbx setup ssh` writes was not listed until added by
  hand.

**Add SSH host.** Fields: Label, Host or alias, Username, Port (22), Identity file. Buttons
Cancel and **Add host**. There is no Test button. Used: Host or alias `lotus-workspace.sbx`,
Username `_default_user_`, the rest left alone.

**Advanced**, in the same dialog: Proxy Command, Jump Host, "Reuse SSH connection for faster
setup" (on), "Reuse one proxy connection" (off), "Reconnect on launch" (on), **"Browser tab
control"** (on): "Lets agents on this host use browser tabs in its workspaces. No access to
files, clipboard, or cookies." There is no "Allow this host's orca CLI to control Orca"
switch, which October's release notes describe.

**After adding.** The first connection took, in H's words, "a long while". Then the host shows under SSH
hosts as "Connected", tagged "Orca server", and again under Servers as "lotus-workspace.sbx ·
Linux · lotus-workspace · Over your SSH connection · v1.4.315". Orca installs its own server
inside the sandbox on first connect (Orca's release notes, read through a mirror). That server's menu:
Disconnect, Open new projects here, Check for updates, Details, Refresh status, Update Orca on
this host, Stop…, Remove…. "Open new projects here" was left alone; `pcseidon` is marked Default.

**Adding the repo.** From Create workspace: a dialog "Open host project", with Host
(`lotus-workspace.sbx`, Connected), Host path (`/home/agent/workspace/lotus-workspace`), and
buttons **Add Git Project** and Open as Folder. Use Add Git Project. The project then shows
in the sidebar with a `main [cli]` row and one row per workspace, each tagged with the host.

**What Orca gives an agent started from a Linear issue.** Two lines: "Linked Linear issue:
AI-2" and the issue's link. Not the description. The branch is made from Linear's branch
format.

## 7. Orca's skills

How they get into a sandbox: `sbx skills add`, from the desktop (W1). Seen working for
`orca-linear`. A skill is a set of instructions. The `orca` program is in the sandbox with or
without it, at `/home/agent/.orca/cli/bin/orca`, so a skill that is left out is not a
capability that is blocked.

The names and descriptions below are from a third-party listing of Orca's repo (Report), not
from Orca. Confirm them before coding (V4).

| Skill | What it tells an agent how to do | Notes for the wizard's explanation |
|---|---|---|
| `orca-linear` | Read the Linear issue linked to its workspace, post updates, move it between states, attach pull request links, set fields, search, create follow-up issues | Needed for an agent to read its own task. Needs W2 and W3 as well |
| `orchestration` | Coordinate several agents: messages between them, hand out tasks, wait for workers, run a coordinator loop | The basis for a separate reviewing agent, and later for a dispatcher |
| `orca-cli` | Operate Orca's worktrees, terminals, repos, automations and its built-in browser; start agents in worktrees; hand work over | In a sandbox it reaches only that sandbox (Seen: `orca host list`). Its browser part depends on "Browser tab control" |
| `computer-use` | Look at and operate desktop app windows through screenshots, clicks and typing | A sandbox has no desktop. Listed because H asked for all |
| `orca-emulator` | Drive an iOS simulator shown in Orca | For mobile projects |
| `orca-emulator-android` | Drive an Android emulator or device through Orca and adb | For mobile projects |
| `orca-per-workspace-env` | Set up and repair a disposable runtime per workspace, from `environmentRecipes` in `orca.yaml` | May answer "one WordPress per worktree" for `lotus-workspace` (L4) |
| `linear-tickets` | The same as `orca-linear`, under its old name | Q4 |

Orca's own install buttons, as H named them: "General > Command Line > Orca skill for
agents", "Orchestration skill", "Browser Use skill", "Mobile > Agent mobile emulator control >
Orca CLI Skill". Which repo skill each one installs is not confirmed (V4). No skill in the
listing is called "Browser Use".

## 8. Other things seen that night

**`sbx` 0.57.0**

- `sbx skills add URL --skill NAME` printed "Added 1 skill into
  `%LOCALAPPDATA%\\DockerSandboxes\\sandboxes\\state\\agent-skills`".
- `/home/agent/.claude/skills` in the sandbox is a read-only mount of that store. `mkdir -p`
  on it succeeds; writing a file fails with "Read-only file system".
- The mode is chosen when a sandbox is created (`--skills readonly|readwrite|off`). A
  read-write sandbox can change the skills every other sandbox loads (Docs).
- A blocked request gets HTTP 403, "Approval required for HOST:443". `sbx policy log` shows
  it. The proxy is at `gateway.docker.internal:3128`.

**Inside the sandbox**, from the agent's `env.md`

- Debian 13 on Docker Hardened Images; user `agent`, passwordless `sudo`, in the `docker`
  group; Docker 29.10.2 with its daemon reachable.
- Installed: git, gh, Python 3.14, uv, curl, jq, ripgrep, make. Not installed: PHP, Composer,
  WP-CLI, MySQL, Node, npm, a C compiler.
- The clone is at `/home/agent/workspace/lotus-workspace`, remote over HTTPS. Orca puts each
  task's worktree under `/home/agent/orca/workspaces/lotus-workspace/`.
- Claude Code runs with permission prompts off.
- Through Orca, the agent acts as H in Linear.

**Linear**

- The team's issue ids start `AI-`.
- Settings → Integrations → GitHub shows: the `ootz0rz` connection with "Code access
  enabled"; "Your personal GitHub account: Connected"; "Link commits to issues" on; "Treat
  assignees as owners" on; "GitHub issue sync: No repositories linked"; "Comments in GitHub"
  on for private repositories, with "Include issue descriptions in comments" on; branch
  format `{{username}}/{{label: feature}}/{{identifier}}--{{title}}`.
- That page does not list the repos Linear can see.
- A file name such as `AGENTS.md` typed into an issue becomes a web link. Backticks stop it.

## 9. Proposed order of work

_Overtaken 2026-12-21. H: "work through whole list of updates, ask me anything you need as
you go along". Steps 3 and 4 are done; 1, 2 and 5 are in the roadmap's "Next"._

1. H answers the questions still open (Q4, Q5, Q6, Q8, Q9); V1, V3 and V4 are checked.
2. Whatever Q9 shows did not pass in the end-to-end check is tried again by hand (V7).
3. T1 to T3: the working agreement. Then W1 to W11. Test offline as before.
4. D1 to D6.
5. Re-run `project` on the desktop: it should skip what is done, apply W2, walk through W3,
   and open the pull request for T5.

## 10. What was done on 2026-12-21

H's go, in full: "1) this version looks good 2) work through whole list of updates, ask me
anything you need as you go along". "This version" is the setup check's issue text below.

### The setup check, as agreed

H asked for "some sort of default test we can include as part of wizard's info". Two
changes of his shaped it: "didn't we want to make github responsible for branch cleanup?
… then e2e test shouldn't tell agent to do it", and "I also don't care to test if the
agents can create a test issue".

```
Title: Setup check: lotus-workspace

This issue checks the setup, not the code. Do these steps in order and nothing else.
Follow the working agreement in `AGENTS.md`. Do not set this issue's status yourself.

1. Comment on this issue: "Setup check started."
2. Append one line to `.agentsetup/checks.md`, creating the file if it is missing:
   `- YYYY-MM-DD, <this issue's id>: setup check`
3. Open a draft pull request.
4. Ask H which word to add to the end of that line, and wait for the answer. Add it.
5. Have a second agent review the change. Write the outcome in the pull request.
6. Under "How it was verified", give the host names from `orca host list --json`
   and the status code of a request to https://example.com.
7. Mark the pull request ready and wait for H's approval.
8. Once approved: merge, then comment on this issue with the pull request's link.
```

One difference from the text H saw: `AGENTS.md` is in backticks, because Linear turns a
bare file name into a web link (section 8).

What each step is there to show, and what H ticks afterwards:

| Step | Shows | Ticked as |
|---|---|---|
| The agent is given only the issue | It can read its task by itself | 1: the "Setup check started" comment appeared |
| 1 | It can write to Linear | the same |
| 3 | Linear's rule for a draft pull request | 2: the issue moved to In Progress |
| 4 | Orca tells H an agent is waiting | 3: "Needs You" showed, and the phone alerted |
| 5 | Review by a second agent works in a sandbox | 4: the review is written in the pull request |
| 5 | The reviewer is a terminal agent, cleaned up by the author | 5: it ran in its own Orca terminal, and that terminal was closed afterwards |
| 6 | The sandbox's `orca` reaches only itself, and the proxy refuses a host that is not allowed | 6: one host and a 403 |
| 7 | Linear's rule for a ready pull request | 7: the issue moved to In Review |
| 8 | The agent merges after approval; Linear's rule for a merge | 8: merged, Done, a comment with the link |
| after 8 | GitHub's branch deletion | 9: the branch is gone, with nobody having deleted it |

The fifth tick was added after H asked for terminal agents, at his word. The issue's text
did not change.

### Built

| What | Where | Items |
|---|---|---|
| The working agreement: the agent reads its issue; a "Linear" section with may and may not; follow-ups become issues; branches are GitHub's to delete | `templates/working-agreement.md`, one line of `templates/pull_request_template.md` | T1, T2, T3 |
| The working agreement, "Agents you start": another agent is started as a terminal agent in Orca and its terminal is closed when it is no longer needed (H, during the work: "I want them to spawn as terminal agents … orca terminal close --tab"). The reviewer is started this way. One box added to the pull request template | `templates/` | T4 |
| `machine`: Orca's skills into `sbx`'s store, seven offered (the old name `linear-tickets` taken out at H's word), each explained; refused names reported; a declined skill remembered | `step_skills` | W1 |
| `api.linear.app` allowed for every sandbox, ahead of the project file's hosts | `REQUIRED_HOSTS`, `step_network` | W2 |
| By-hand step "Give the agent Linear access"; forgotten with the sandbox | `cmd_project` | W3 |
| "Add the sandbox to Orca" rewritten to the labels seen, plus adding each repo as a project, plus "Browser tab control" | `cmd_project` | W4 |
| Orca pairing step rewritten | `cmd_machine` | W5 |
| Linear check rewritten: what the GitHub page should read; the repo list is on GitHub | `cmd_project` | W6 |
| The setup check, per repo, with the nine ticks saved by date; a `check` command | `step_setup_check`, `cmd_check` | W7 |
| The wizard creates the setup-check issue: `orca linear create` on the computer it runs on, the description passed as a file, the issue remembered so a second `check` does not make another; printed text as the fall-back (H: "yes ideally the wizard creates the task") | `create_setup_check_issue` | H34 |
| Yes/no waits for Enter; "Is this done?" defaults to no | `ask_confirm`, `ask_done` | W8 |
| Every by-hand step ends with the versions its labels were read on, and what was not seen | `seen_note`, `SEEN_ON` | W9 |
| Network troubleshooting text, in the Orca step and the README | `network_help` | W10 |
| `status`: skills in the store, the Linear step among by-hand steps, the setup check's result | `cmd_status` | W11 |
| GitHub deletes merged branches: asked per repo, default yes, set through the API, read back | `step_branch_cleanup` | W13 |
| After the clone, ask the sandbox whether it can see the wizard's own repo | `step_wizard_repo_reach` | W14 |
| Docs: facts, architecture, three decision records, roadmap, README, `CLAUDE.md` | `docs/`, root | D1 to D6 |
| `lotus-workspace`: the brief corrected; `docs/dev-environment-notes.md` | H's clone, commit `8c7a330` | L1, L4 |

### Not built

- **W12, a disk size.** See the row above.
- **T6, the agent checking its branch is gone.** Dropped by H.

### Tested, and not

Against stand-ins for `gh` and `sbx`, on Linux, 2026-12-21:

- 125 unit checks: the templates' merging, the setup check's text, the skills listing read
  in three layouts, the wizard's own repo read from four kinds of remote, the prompts, the working agreement's new sections.
- 263 scenario checks over 69 runs of the wizard: dry runs change nothing; a second run changes
  nothing; a rebuilt sandbox asks again for what it lost; a refused skill; a declined
  branch setting; the token reaching this repo, not deliberate and deliberate; the check
  command passing, failing and unfinished; a network rule that was already there; a dry run
  of a finished project asking the sandbox nothing; the issue created through a stand-in for
  Orca, not created twice, refused, declined.
- One full session in a real terminal, with real keys: a `y` without Enter does not answer;
  Enter alone on "Is this done?" means no; the tick boxes.

**Not tested: every one of these steps against real GitHub, real `sbx`, Orca or Windows.**
Roadmap C40 and C47 list them. The stand-ins behave the way Claude believes the tools do, which is
the same belief the code was written from. The by-hand steps were not checked against a
screen again; three screens they mention have never been seen (H37).

### What H's next run will do

`uv run agentsetup.py project lotus-workspace`, on the desktop, dry run first:

- Run `sbx policy allow network` for `api.linear.app` again and record it. The rule H added
  by hand is not in the project file. What `sbx` says to a rule that already exists is not
  known.
- Find "delete merged branches" already on.
- Open a pull request that replaces the working agreement in `lotus-workspace`'s
  `AGENTS.md` (T5, L2).
- Note that the agent's token reaches `agentsetup`, recorded as deliberate.
- Say no skills are recorded for this computer, until `machine` has been run.
- Show "Give the agent Linear access" as not done. It was done by hand: answer yes.
- Show the setup check, and offer to create its issue through Orca (C47). The team's key
  and the project's name are already in the project file. The earlier end-to-end mark
  there is ignored.
