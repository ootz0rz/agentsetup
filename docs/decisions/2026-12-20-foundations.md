# Foundations: the starting shape of the platform

_2026-12-20 · Decided in the setup conversation between H and Claude._

## Context

H has a MacBook with Orca, a phone, and an always-on Windows desktop with Docker's `sbx`
freshly installed. He wants to act as architect and lead for a team of AI agents working on
several projects at once, managed through git, reachable from anywhere.

Two inputs shaped the first pass: an architecture brief written by another agent, which H
shared and asked to be checked step by step against the tools he actually wants to use, and
H's existing `lotusdocker` sandbox, which he no longer wants to use.

## Decision

1. **The desktop runs the agents.** The Mac and the phone are clients.
2. **One `sbx` sandbox per project, with no host folder attached.** The repo is cloned
   inside the sandbox.
3. **Claude only to start.** Codex possibly second, local models possibly later.
4. **Private repos stay on H's personal GitHub account.** An organisation can come later.
5. **Tailscale is the only way in.**
6. **Setup is a wizard**: one cross-platform script that does the GitHub and sandbox steps
   and walks H through the ones only a person can do. Python, run under uv. It lives in
   this repo, under git.
7. **No agent ever sees a token.** Tokens are not pasted into chats and are not read or
   stored by the wizard. They go into the prompts of `sbx` and `gh`.
8. **The agent's token is fine-grained and limited to one repo**: Contents, Pull requests
   and Issues, read and write. Never Administration, Workflows or Secrets.
9. **`agentsetup` stays out of every agent token's reach.**
10. **Starting size per sandbox: 8 CPUs, 16 GB.** H accepted the wizard's defaults:
    "defaults all good".
11. **`lotus-workspace` is the first project**, worked on directly. The old two-repo
    `lotusdocker` method is reference only.
12. **Agents write files in this repo; H commits.**

**Changed later the same day** (see
[2026-12-20-orca-native-tracker.md](2026-12-20-orca-native-tracker.md) and
[architecture](../architecture.md)):

- Point 8: the token no longer has the Issues permission, and it covers all of a project's
  repos, not one repo.
- Point 2: a project may have several repos, all in its one sandbox. H: "For a project with
  several repos, yea I think one sandbox that holds them all."
- Sandbox disks stay in `sbx`'s default location for now; H wants to move them later.

## Why

- **No host folder.** H wants agents isolated from his personal files. If nothing from the
  host is attached, there is nothing to leak or damage. The cost is that the working copy
  is inside a virtual disk and cannot be browsed from Windows; git is the way in and out.
- **One sandbox per project.** A project's tools, services and token stay separate from
  every other project's.
- **Claude only.** One agent is enough to prove the platform. A sandbox takes one main
  agent; others are added as mixins later without rebuilding the design.
- **Personal account.** H has GitHub Pro, which already provides rulesets on private repos.
  An organisation adds nothing needed today.
- **A wizard.** H asked for a script over a written guide, and for it to cover the by-hand
  steps too: "almost like a wizard".
- **uv.** H's condition for Python: "as long as its in a uv env". A single file with its
  dependencies declared inline needs no install step.
- **Tokens.** A token an agent has seen is a token an agent can misuse or leak into a log.

## Alternatives

- **Attach the Windows clone to the sandbox.** Simpler to browse, but it puts a host folder
  in the agent's reach.
- **Keep using `lotusdocker`.** H: "I no longer wish to use the old sandbox method."
- **A GitHub organisation now**, as the other agent's brief proposed. H: later.
- **The brief's fuller structure from day one**, such as its 12 agent roles. H agreed extras
  can be layered on later.

## Learnings

- 2026-12-20: Sandbox files are not in a project folder on the host. They are inside virtual
  disk images under `%LOCALAPPDATA%\DockerSandboxes`. H asked where they were and the first
  answer described project folders instead; the storage location is now recorded in
  [facts.md](../facts.md).
- 2026-12-20: Storage is on the system drive by default and H wants to choose the drive.
  This was not part of the first pass. Open: [architecture §6](../architecture.md#6-where-sandbox-disks-live-default-for-now).
- 2026-12-20: H's own Claude settings and plugins are not carried into a sandbox. The
  `superpowers` plugin that lotus enables will not be there.
- 2026-12-20: The wizard was started before H had finished discussing. H: "Don't get carried
  away, we are still in discussion mode". The rule "discuss, agree, then change" in
  `CLAUDE.md` comes from this.
