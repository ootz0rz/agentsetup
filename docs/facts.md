# Facts: what the tools actually do

_Last updated: 2026-12-20_

The design rests on these. Each row says how we know and when it was checked. Tools change
monthly, so re-check a row before building on it if its date is old.

**How we know**

- **Seen**: observed on H's own account or machine.
- **Docs**: read in the vendor's documentation or changelog. Not tried by us.
- **Report**: said by a third party. Treat as a lead, not a fact.
- **Not tested**: we expect it, nobody has tried it.

Rows marked _link not kept_ were read on 2026-12-20 before this file existed. The content
was recorded, the address was not. Start from the entry points listed under each heading.

## GitHub issues: status

Entry points: [About issue statuses](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issue-statuses)
· [changelog 2026-11-23](https://blog.github.com/changelog/2026-11-23-issue-statuses-and-repository-boards-are-in-public-preview/)
· [changelog 2026-12-10](https://blog.github.com/changelog/2026-12-10-issue-statuses-and-repository-boards-public-preview-improvements-public-preview/)

| Fact | How we know | Checked |
|---|---|---|
| Issues carry a status. It is a public preview and may change | Docs | 2026-12-20 |
| H's account has it: the status menu appears when creating an issue in `agentsetup` | Seen (H's screenshot) | 2026-12-20 |
| Seven statuses. Open: Backlog, Todo, In progress, In review. Closed: Done, Not planned, Duplicate | Docs | 2026-12-20 |
| H's menu also shows **Draft** above Backlog when creating an issue. GitHub's status page, in the copy read (late November), does not list it. GitHub's MCP server README says issue creation accepts Draft. What Draft does is unknown | Seen + Docs | 2026-12-20 |
| A new or reopened issue gets Backlog unless another is chosen. Older issues have no status until one is set. A status can be changed but not removed | Docs | 2026-12-20 |
| Setting Done, Not planned or Duplicate closes the issue. Setting an open status on a closed issue reopens it | Docs | 2026-12-20 |
| The list cannot be customised yet. GitHub staff said customisation will come with team-level ownership | Docs (staff reply in [feedback discussion](https://github.com/orgs/community/discussions/212151)) | 2026-12-20 |
| Who may set a status: people with triage access or higher, GitHub Apps with Issues write, and Actions' `GITHUB_TOKEN` with `issues: write`. The page does not mention personal access tokens | Docs | 2026-12-20 |
| REST: a `status` parameter on create and update issue. GraphQL: a `status` field and a `setIssueStatus` mutation. Updating an issue with a fine-grained token needs Issues write | Docs ([REST issues](https://docs.github.com/en/rest/issues/issues)) | 2026-12-20 |
| A fine-grained token with Issues write can set a status | **Not tested** | |
| GitHub moves status by itself, forward only: a linked draft PR moves the issue to In progress; a linked PR that is ready for review moves it to In review; assigning a person moves Backlog to Todo. If the last ready PR goes back to draft, closes unmerged or is unlinked, In review falls back to In progress | Docs | 2026-12-20 |
| Only PRs in the same repo, or in a public repo, trigger those moves | Docs | 2026-12-20 |
| "Assigning an agent moves the issue to In progress" refers to agents GitHub knows as agents, such as Copilot. An agent using H's token is H as far as GitHub can tell | Docs + reasoning | 2026-12-20 |
| A status change may leave no event in the issue history saying who made it | Report (user comment in the feedback discussion) | 2026-12-20 |
| Search and lists accept a `status:` filter | Docs | 2026-12-20 |

## GitHub issues: types and fields

| Fact | How we know | Checked |
|---|---|---|
| Issue types and issue fields became available for repos on personal accounts on 2026-11-11 | Docs (changelog, _link not kept_) | 2026-12-20 |
| H's account: Settings, Planning shows Issue types and Issue fields | Seen (H's screenshots) | 2026-12-20 |
| H's account has three types: Task, Bug, Feature. Limit 25 | Seen | 2026-12-20 |
| H's account has no fields yet. GitHub offers a starter set: Priority, Start date, Target date, Effort. Limit 25 | Seen + Docs | 2026-12-20 |
| Types and fields are defined once on the account and apply to all its repos | Seen (wording on H's settings page) | 2026-12-20 |
| REST: `type` and `issue_field_values` on create and update. Setting either needs push access. Without it the type change is dropped silently | Docs ([REST issues](https://docs.github.com/en/rest/issues/issues), copy from 2026-11-11) | 2026-12-20 |
| A field value can be sent as a suggestion (`suggest: true`, with `rationale` and `confidence`) that waits for a person to review it instead of being applied | Docs (same page). **Not tested** | 2026-12-20 |

## GitHub issues: artifacts

Entry points: [Using artifacts with issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/using-artifacts-with-issues)
· [REST: issue artifacts](https://docs.github.com/en/rest/issues/artifacts)
· [changelog 2026-12-10](https://blog.github.com/changelog/2026-12-10-issue-artifacts-ga/)

| Fact | How we know | Checked |
|---|---|---|
| An artifact is a named piece of content attached to an issue: a Markdown document, a plan, a link, or an HTML file | Docs | 2026-12-20 |
| Generally available since 2026-12-10. The changelog names Free, Team and Enterprise Cloud; it does not name Pro, which H has. Not tried on H's account | Docs | 2026-12-20 |
| Every edit makes a new version, with author and time. Old versions can be viewed. Restoring one is done from the CLI and is saved as a new version | Docs | 2026-12-20 |
| Deleting an artifact is permanent and removes its version history | Docs | 2026-12-20 |
| REST: list, get (with versions), create, update, delete under `/repos/{owner}/{repo}/issues/{n}/artifacts`. Reading needs Issues read. Creating, updating and deleting need Issues write | Docs | 2026-12-20 |
| So the agent token we planned (Issues write) could permanently delete artifacts | Docs + reasoning. **Not tested** | 2026-12-20 |
| CLI: `gh issue artifact` creates, edits, lists, views, downloads and deletes. Needs `gh` 2.103.0 or later | Docs | 2026-12-20 |
| HTML artifacts open as source. Preview renders them in a restricted sandbox | Docs | 2026-12-20 |
| Artifacts attach to issues only, not pull requests | Report | 2026-12-20 |
| Agents do not read an issue's artifacts unless told to | Report | 2026-12-20 |
| Size and count limits | Not stated in the docs read | 2026-12-20 |
| Pull requests have their own artifacts since 2026-12-15, in public preview: Markdown or HTML tied to a commit, such as before-and-after screenshots | Docs ([changelog](https://blog.github.com/changelog/2026-12-15-pull-request-artifacts-public-preview/)) | 2026-12-20 |

## GitHub: boards, Projects and the issues dashboard

| Fact | How we know | Checked |
|---|---|---|
| A repository's saved views can use a board layout grouped by status. Dragging a card changes the issue's status. Columns can be hidden | Docs | 2026-12-20 |
| A Project holds references to issues, not copies. An edit made on the board lands on the issue | Docs (_link not kept_) | 2026-12-20 |
| A Project's own Status column and custom fields live on the Project, not on the issue | Docs (_link not kept_) | 2026-12-20 |
| A Project can mirror issue status both ways: Workflows, "Sync with issue status". Off by default since 2026-12-10. It matches options by name. It applies only when the Project and the repo have the same owner | Docs | 2026-12-20 |
| With sync on, moving a card to a matching column sets the issue's status, which can close or reopen the issue | Docs | 2026-12-20 |
| Fine-grained tokens cannot reach a Project owned by a personal account. A classic token with `project` and `repo` scopes can, and it reaches every repo on the account | Docs (_link not kept_) | 2026-12-20 |
| Project boards cannot group by label. They can filter and slice by label | Docs (_link not kept_) | 2026-12-20 |
| Auto-add workflows per Project: 1 on Free, 5 on Pro | Docs (_link not kept_) | 2026-12-20 |
| The issues dashboard (`github.com/issues`) keeps saved searches across all repos, up to 25, with AND/OR | Docs (_link not kept_) | 2026-12-20 |
| Whether the dashboard's saved views offer a board layout, or only lists | **Not tested** | |

## GitHub: protection, tokens, Actions

| Fact | How we know | Checked |
|---|---|---|
| Rulesets on a private repo need GitHub Pro on a personal account. H has Pro | Docs (_link not kept_) + H | 2026-12-20 |
| A ruleset can restrict deletion and block force pushes on the default branch, with an empty bypass list | Docs (_link not kept_). Not applied yet | 2026-12-20 |
| In a repo owned by a personal account, only that account can delete an issue. Deletion is permanent | Docs ([Deleting an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/deleting-an-issue)) | 2026-12-20 |
| Whether a fine-grained token issued by the owner, with Issues write, can delete an issue | **Not tested** | |
| Creating, editing and deleting an issue comment needs Issues write **or** Pull requests write. The docs do not say whether Pull requests write is confined to comments on pull requests | Docs ([REST: issue comments](https://docs.github.com/en/rest/issues/comments), copy from 2026-10-21) | 2026-12-20 |
| Creating, editing and deleting an issue artifact needs Issues write, with no alternative. Reading one needs Issues read or Pull requests read | Docs ([REST: issue artifacts](https://docs.github.com/en/rest/issues/artifacts)) | 2026-12-20 |
| GitHub has no permission that allows commenting on issues without also allowing edits and deletions | Docs, inferred from the rows above | 2026-12-20 |
| A fine-grained token cannot be used on a repo where the account is only a collaborator. A second account invited to H's repos would need a classic token | Docs ([Managing your personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)) | 2026-12-20 |
| A fine-grained token can be limited to one repo and to chosen permissions. Without Administration it cannot delete the repo or change rulesets | Docs (_link not kept_) | 2026-12-20 |
| The page that creates a fine-grained token accepts pre-filled name, expiry and permissions in the URL. It does not accept a pre-selected repo | Docs (_link not kept_) | 2026-12-20 |
| Actions on Pro: $18 of usage a month is included. The 1-core `ubuntu-slim` runner costs $0.002 a minute. Each job rounds up to a whole minute | Docs (_link not kept_) | 2026-12-20 |
| Actions built on Node 20 no longer run. Use `actions/github-script@v8` | Docs (_link not kept_) | 2026-12-20 |

## Linear

Read on 2026-12-20. **No workspace has been created and nothing has been tried.**

| Fact | How we know | Checked |
|---|---|---|
| Agents installed in a workspace do not count as billable users. They install as apps, can be assigned and mentioned, and can comment | Docs ([Linear developers: agents](https://linear.app/developers/agents)) | 2026-12-20 |
| A personal API key acts as the person who made it. It can be limited to chosen permissions (Read, Write, Admin, Create issues, Create comments) and to chosen teams | Report (several setup guides describing Linear's key screen) | 2026-12-20 |
| Create issues and Create comments are enough to file and comment. Changing or deleting an existing issue needs Write or Admin | Report (same guides) | 2026-12-20 |
| A deleted issue stays in the team's "Recently deleted" for 30 days and can be restored, then is gone for good | Docs ([delete and archive](https://linear.app/docs/delete-archive-issues)). One other Linear page is reported to say 14 days | 2026-12-20 |
| Statuses are set per team | Docs ([teams](https://linear.app/docs/teams)) | 2026-12-20 |
| Linear's GitHub integration links a pull request by the issue id and moves the issue as the pull request goes from draft to merged. A GitLab integration exists. Sources disagree on Bitbucket | Docs ([GitHub Marketplace listing](https://github.com/marketplace/linear)) + Report | 2026-12-20 |
| Plans: Free has unlimited members, 250 issues and 2 teams. Basic is $10 a user a month billed yearly, with unlimited issues and 5 teams. Business is $16, with unlimited teams, private teams and guests | Report (several pricing reviews, consistent) | 2026-12-20 |
| On the Free plan every member is an admin | Report | 2026-12-20 |
| Whether Linear has custom fields. From memory it uses labels instead | **Not checked** | |
| Orca connects to Linear with a personal API key pasted into its settings, then a choice of teams to show | Docs ([Orca: Linear](https://orca.dev/docs/review/linear)) | 2026-12-20 |
| Orca's agent commands for Linear (`orca linear`, and a skill) create, update and list issues and manage relations. Comment and delete commands are not listed | Docs (same page) | 2026-12-20 |
| Orca keeps a separate Linear connection per host, and `orca linear connect` takes a key on a headless host | Docs ([Orca release v1.4.263](https://github.com/stablyai/orca/releases/tag/v1.4.263)) | 2026-12-20 |
| For a paired Orca server, the connection is added in Settings, Integrations, Linear with that server picked in the Host menu, or from the server's own shell. SSH targets are not mentioned | Docs ([Orca CLI reference](https://orca.dev/docs/cli/reference)) | 2026-12-20 |
| `orca linear` commands: read (issue, search, list, teams, projects, views); write (save-issue, create, relation, attach, and setters for status, assignee, priority, estimate, due date, label); comments (add, edit, delete). No command that deletes an issue is listed | Docs (same page) | 2026-12-20 |
| Orca's docs do not say which key permissions it needs, or whether a limited key works | Docs (same page) | 2026-12-20 |
| Orca has two settings pages for this. Task Sources decides which trackers appear on the Tasks page. Integrations, Linear is where the key is pasted. Switching Linear on in the first does not connect it | Report (issue 11328 on Orca's repo, from July 2026) | 2026-12-20 |
| H's Orca on the Mac showed only GitHub and Jira when he looked for Linear. He then got Linear connected and created a task with it. What fixed it was not reported | Seen (H) | 2026-12-20 |
| Linear groups a team's statuses into fixed categories: Backlog, Unstarted, Started, Completed, Canceled. A team can also have a Triage page | Docs ([team pages](https://linear.app/docs/default-team-pages)) | 2026-12-20 |
| `orca linear connect` reads the key from standard input, so it stays out of the command line and shell history. It calls the same connection the settings page uses | Docs ([Orca pull request 43770](https://github.com/stablyai/orca/pull/43770)) | 2026-12-20 |
| Connecting Linear in the desktop app does not connect it for agents on a remote Orca host. That host needs its own connection | Report (issue 55498 on Orca's repo, December 2026) | 2026-12-20 |
| A pull request links to a Linear issue when the issue id is in the branch name or the pull request title, or follows a word such as "fixes" in the description. Several pull requests can link to one issue that way. Nothing has to be switched on | Docs ([Linear: GitHub integration](https://linear.app/integrations/github)) | 2026-12-20 |
| Whether pull requests from different repos can link to the same issue | Not stated on that page. **Not tested** | |
| The rules that move an issue's status with its pull request are set per team, at Team settings, Issues, Rules, Pull request and commit automations. A status can be set for when a pull request is drafted, opened, has a review requested, is ready for merge, and is merged | Docs ([Linear: GitHub](https://linear.app/docs/github)) | 2026-12-20 |
| The defaults already move a linked issue to In Progress when its pull request opens and to Done when it merges. "Ready for merge" only fires if a review rule is also set | Docs (same page) | 2026-12-20 |
| A different path for those rules (Workflows & automations) came from a third-party article and was given to H first. He could not find it. The path above is Linear's own | Seen (H) + Docs | 2026-12-20 |
| The AI Agents team's pull request rules as set: draft opened, In Progress. Pull request or commit opened, In Review. Review request or activity, In Review. Ready for merge, no action. Pull request or commit merged, Done. Closed without merging, no action. No branch-specific rules | Seen (H's screenshot) | 2026-12-20 |
| H then changed the rules (second screenshot, 13:18): draft opened, In Progress. Opened, In Progress. Review request or activity, In Review. Ready for merge, In Progress. Merged, Done. Closed without merging, Done. His aim: In Review only while a pull request is waiting for his review | Seen (H's screenshot) | 2026-12-20 |
| H set the rules to the proposed values (third screenshot, 13:21): draft opened, In Progress. Opened, In Review. Review request or activity, In Review. Ready for merge, no action. Merged, Done. Closed without merging, no action | Seen (H's screenshot) | 2026-12-20 |
| GitHub does not let a pull request's author be requested as its reviewer, or approve it. An agent using H's token opens pull requests as H, so it cannot ask H for a review and H cannot approve | Background knowledge of GitHub, not re-read today | 2026-12-20 |
| Linear's "ready for merge" rule needs GitHub to report the pull request as mergeable, with a review or checks present, and only fires if a review rule is also set | Docs ([Linear: GitHub](https://linear.app/docs/github)) | 2026-12-20 |
| Whether converting an open pull request back to a draft moves its Linear issue back to the draft status | **Not tested** | |
| The "opened" and "merged" rules cover commits as well as pull requests. Whether a pushed commit that names an issue with a closing word moves the issue to In Review before its pull request is ready | **Not tested** | |
| The same team: auto-close stale issues is on, after 6 months, setting Canceled. Auto-close parent issues and auto-close sub-issues are off. Closed items are auto-archived after 6 months | Seen (H's screenshot) | 2026-12-20 |
| Auto-close skips issues in an unfinished project or an active cycle. When it fires it leaves a history entry and notifies subscribers, and changing the status reopens the issue | Docs ([delete and archive](https://linear.app/docs/delete-archive-issues)) | 2026-12-20 |
| Archiving is automatic. Archived issues can be restored from the team's archives | Docs (same page) | 2026-12-20 |
| Linear has two separate status lists: issue statuses, per team, and project statuses, for a project as a whole. H's project statuses: Backlog, Planned, In Progress, In Review, Completed, Canceled. The issue statuses offered in the rules include In Progress, In Review and Done | Seen (H's screenshots) | 2026-12-20 |
| Linear's sync of GitHub issues is a separate feature that has to be set up on purpose | Docs (same Linear page) | 2026-12-20 |
| H's Linear: workspace `hardeepme`, team "AI Agents", project "Lotus Wellness Center Website", GitHub integration connected to `lotus-workspace`. H saw no pull request options when connecting, only the permissions Linear's GitHub app asks for | Seen (H) | 2026-12-20 |
| Linear does not notify a person about their own activity. An agent working through a person's own API key produces no notifications for that person. People are subscribed to an issue when they create it, are assigned it, comment on it or are mentioned | Report (another user's write-up of hitting this; Linear's inbox description) | 2026-12-20 |
| An agent installed as a Linear app comments and is mentioned under its own name | Docs ([Linear developers: agents](https://linear.app/developers/agents)) | 2026-12-20 |
| Orca shows an amber question mark on a worktree whose agent is waiting on a permission or a question, counts it under "Needs You" in the sidebar, and has a dashboard column for it | Docs ([Orca: agents and sessions](https://orca.dev/docs/model/agents-sessions)) | 2026-12-20 |
| Orca sends a desktop notification when an agent finishes or needs attention. A separate "Agent Needs Input" switch exists for desktop and phone alerts | Report (issues and a pull request on Orca's repo; whether H's version has the separate switch is not checked) | 2026-12-20 |
| A sandbox that is an SSH target can hold its own Linear connection with a key limited to one team and to read, create issues and create comments, and Orca's task list and agent commands still work with it | **Not tested**. The check that decides whether Linear fits | |
| Jira does not bill service accounts; five are free | Report | 2026-12-20 |
| Plane bills each admin or member account. Whether agent accounts are exempt was not established | Report | 2026-12-20 |

## Self-hosted trackers

Read on 2026-12-20 after H said self-hosting a task system is acceptable. **None has been
installed or tried.** The question asked of each: can an agent's account be allowed to
create, comment and move tasks, but not delete them?

| Fact | How we know | Checked |
|---|---|---|
| **OpenProject**, Community edition: free to self-host, GPLv3 | Report (pricing review) | 2026-12-20 |
| OpenProject has separate permissions for: add, edit, add comments, edit own comments, moderate comments, add attachments, change status, delete. Changing status and adding attachments work without the edit permission | Docs ([permissions guide](https://www.openproject.org/docs/system-admin-guide/users-permissions/permissions-guide/)) | 2026-12-20 |
| OpenProject lists no permission for deleting a comment or a task's history | Docs (same page) | 2026-12-20 |
| OpenProject: which status changes are allowed is set per role and per task type | Report. Matches the vendor's workflow feature; vendor page not read today | 2026-12-20 |
| OpenProject: an API token acts as its user, with that user's permissions. Deleting through the API needs the delete permission | Docs ([API: work packages](https://www.openproject.org/docs/api/endpoints/work-packages/)) + Report | 2026-12-20 |
| OpenProject links GitHub pull requests to tasks through a webhook per repo and shows each pull request's state on the task. A reference in the pull request description makes the link. A GitLab integration also exists | Docs ([GitHub integration](https://www.openproject.org/docs/system-admin-guide/integrations/github-integration/)) + Report | 2026-12-20 |
| Whether OpenProject can move a task's status when a pull request opens or merges | Not established | |
| OpenProject's MCP server is included in the Community edition in recent releases | Docs (release notes on GitHub) | 2026-12-20 |
| **Redmine**: free, open source. Separate permissions for add issues, edit issues, edit own issues, add notes, edit notes, edit own notes, delete issues. Allowed status changes are set per role and per tracker. API key per user. An official Docker image exists | Docs ([roles](https://www.redmine.org/projects/redmine/wiki/RedmineRoles)) + Report | 2026-12-20 |
| **YouTrack Server**: free to self-host for up to 10 users. Proprietary. Linux and Windows Docker images | Docs ([download page](https://jetbrains.com/youtrack/download/get_youtrack.html)) | 2026-12-20 |
| YouTrack: deleting an issue needs its own permission, even for an issue the user created. Deleting a comment in the web interface hides it and it can be restored; removing it for good needs a stronger permission | Docs ([permissions](https://www.jetbrains.com/help/youtrack/server/youtrack-permissions-reference.html)) + Report | 2026-12-20 |
| YouTrack: a token cannot be narrowed. It carries everything its account may do, so limits have to come from the account's role. JetBrains publishes an official command-line client aimed at people and agents | Docs ([youtrack-cli](https://github.com/JetBrains/youtrack-cli)) | 2026-12-20 |
| YouTrack: each agent account would count against the 10 users | Reasoning | 2026-12-20 |
| **Plane**, Community edition: a task can be deleted by whoever created it, or by the project lead. So an agent could delete tasks it filed, though not H's | Report (reading of Plane's source in a third-party issue) | 2026-12-20 |
| **Forgejo / Gitea**: the same model as GitHub. A token's `write:issue` scope includes delete, and write access to a repo includes deleting issues and comments. No gain | Docs ([token scopes](https://forgejo.org/docs/v15.0/user/authentication/token-scope/), [repo permissions](https://forgejo.org/docs/v15.0/user/collaboration/repo-permissions/)) | 2026-12-20 |
| **Plane**, Community edition: AGPL, free, no user limit. Paid features live in a separate closed edition | Docs (Plane's own pages) | 2026-12-20 |
| Plane project roles on every plan: Admin, Contributor, Commenter, Guest. A Contributor can create, edit and move any work item, but delete only the ones it created. A Commenter can comment and submit to Intake, nothing more | Docs ([permissions matrix](https://docs.plane.so/roles-and-permissions/permissions-matrix)) | 2026-12-20 |
| Plane: only a comment's author can delete it, admins included. Only project admins can change states and labels. Earlier versions of a work item's description can be restored | Docs (same page) | 2026-12-20 |
| Plane: deleted work items and pages go to a Trash and can be restored for 60 days. Announced 2026-11-30 for the Free plan and above. Whether the Community edition has it yet is **not checked**; its version numbers differ from the commercial edition's | Docs ([changelog](https://plane.so/changelog/26-11-30-trash-your-work-revamp-and-more)) | 2026-12-20 |
| Plane Community has no custom fields, no work item types, no approval or state-change rules, no wiki, no time tracking | Report (several reviews; consistent with Plane's pricing pages) | 2026-12-20 |
| Plane's GitHub and GitLab integrations start on the paid Pro plan | Report | 2026-12-20 |
| Plane's phone app does not support the Community edition | Docs ([plane.so/mobile](https://plane.so/mobile)) | 2026-12-20 |
| Plane has views that span projects in a workspace. Plane's MCP server is a separate program that works with a self-hosted instance and a personal token | Docs + Report | 2026-12-20 |
| Plane Pro is priced per seat, $6 a month billed yearly | Docs (Plane's blog) | 2026-12-20 |
| **It's a Plan** (`croffasia/itsaplan`): AGPL, self-hosted only. Free edition includes custom fields, states, issue types, docs with revision history and locked pages | Docs (its README and site; vendor-written) | 2026-12-20 |
| It's a Plan: an agent is a project member with its own username, role and permissions. Who may delete an issue is not stated | Docs (vendor) | 2026-12-20 |
| It's a Plan: pull requests on GitHub, GitLab, Gitea, Forgejo and Bitbucket link by an issue key, and the issue moves when the pull request opens and merges. REST API, built-in MCP, webhooks | Docs (vendor) | 2026-12-20 |
| It's a Plan: copyright 2026, one named author, about 2.5k stars and 688 commits when read. Paid plans from $240 a year per instance add an audit log and more | Docs (vendor) | 2026-12-20 |
| **Multica** (`multica-ai/multica`): a board plus a daemon that launches agent programs on machines you connect. About 56,800 stars. Licence is Apache 2.0 text with added conditions; the repo calls it source-available. Free to self-host for your own use | Report (its repo page could not be read) | 2026-12-20 |
| Multica lists GitHub, GitLab, Gitea and Forgejo as Git hosts. Not Bitbucket. Phone: an iOS build from source only | Report | 2026-12-20 |
| Multica's roles, delete rules, custom statuses and fields | **Not checked** | |
| **AgentRQ** (`agentrq/agentrq`): self-hosted task manager and agent supervisor. AGPL. About 1.2k stars. Sign-in needs Google OAuth credentials | Docs (its README) | 2026-12-20 |
| AgentRQ: each workspace has its own MCP address and token, so an agent sees one workspace. Workspace agents have no delete action. Agents ask the human for permission in real time | Docs (README) | 2026-12-20 |
| AgentRQ: tasks have a title, body, assignee and a small fixed set of statuses. No custom fields. Its shared notes board expires a document 30 days after its last save | Docs (README) | 2026-12-20 |
| AgentRQ: enrolling a machine lets anyone signed in as the account run commands on it | Docs (README, stated limitation) | 2026-12-20 |
| **Simple Issue Tracker** (`TypoStudio/issue-tracker`): agents have bot accounts; an agent's status change is held as a proposal until a person approves it; per-issue history with revert. Source-available licence. 2 stars and 43 commits when read | Docs (README) | 2026-12-20 |
| **Vibe Kanban**: its company shut down in April 2026. Community-maintained, local only | Docs (its site) + Report | 2026-12-20 |
| **Paperclip**: MIT. Runs agents as an organisation with tickets and permissions. An orchestrator; plugging in an outside ticket system is on its roadmap | Docs (README) | 2026-12-20 |
| Trackers that keep tasks as files in the repo: Beads, Backlog.md, Ticks, Task Master | Report (a vendor's comparison) | 2026-12-20 |
| **GitLab**, self-managed: deleting issues is for the Planner and Owner roles; others can delete only issues they wrote. Editing someone else's comment is for Maintainer and Owner. Project access tokens, which act as bot users, are in every tier | Docs ([permissions](https://docs.gitlab.com/user/permissions)) | 2026-12-20 |
| Where a tracker would run on the desktop. `sbx` does not need Docker Desktop, so the desktop may have no general Docker engine | **Not checked** | |
| A sandbox can reach a tracker on the desktop. `sbx` blocks private network ranges by default | **Not tested** | |
| How Orca and the phone would show tasks from a self-hosted tracker | **Not checked** | |

## Docker Sandboxes (`sbx`)

Entry points: [Docker Sandboxes](https://docs.docker.com/ai/sandboxes/) · [`sbx` CLI reference](https://docs.docker.com/reference/cli/sbx/)

| Fact | How we know | Checked |
|---|---|---|
| `sbx` works on H's desktop: H created a test Claude sandbox | Seen (H) | 2026-12-20 |
| Each sandbox is a small virtual machine with its own filesystem, network and Docker daemon | Docs | 2026-12-20 |
| On Windows it needs Windows 11 x64 and the Windows Hypervisor Platform | Docs (_link not kept_) | 2026-12-20 |
| A sandbox can be created with no host folder attached: `sbx create --name NAME claude`. Needs `sbx` 0.42.0 or later. Its working directory is `/home/agent/workspace` | Docs (_link not kept_) | 2026-12-20 |
| Defaults: all CPUs; memory half the host, capped at 32 GiB; 20 GB root disk; 10 GB Docker data disk | Docs (_link not kept_) | 2026-12-20 |
| `sbx secret set github --sandbox NAME` stores a GitHub token. A proxy on the host adds it to requests, so the token is not inside the sandbox | Docs (_link not kept_) | 2026-12-20 |
| GitHub is the only built-in sign-on service. GitLab and Gitea come as kits. No Bitbucket kit was found. SSH agent forwarding exists, and an experimental `sbx secret set-custom` | Docs (_link not kept_) | 2026-12-20 |
| Network presets: Open, Balanced, Locked Down. Private IP ranges are blocked by default. `sbx policy allow network --sandbox NAME` adds an allowance | Docs (_link not kept_) | 2026-12-20 |
| `sbx setup ssh` gives each sandbox a host name, `NAME.sbx`, reachable only from the machine that runs it | Docs (_link not kept_) | 2026-12-20 |
| One main agent per sandbox. Other agents are added as mixins. A Codex mixin exists | Docs (_link not kept_) | 2026-12-20 |
| H's user-level Claude settings and plugins are not carried into a sandbox | Docs (_link not kept_) | 2026-12-20 |
| On Windows, sandbox data lives in `%LOCALAPPDATA%\DockerSandboxes`. On H's desktop that folder holds `bin`, `libexec` and `sandboxes`; `sandboxes` holds `cache`, `config`, `data`, `logs`, `state` | Seen (names-only listing) | 2026-12-20 |
| A sandbox's files are inside virtual disk images. They cannot be browsed from Windows | Docs (_link not kept_) | 2026-12-20 |
| There is one storage location for all sandboxes on a machine | Docs, inferred (_link not kept_) | 2026-12-20 |
| Docker offers no supported way to move sandbox storage on Windows. An open issue asks for one and has no maintainer answer. The installer's `INSTALLFOLDER` option moves the program, not the data | Docs ([sbx-releases issue 228](https://github.com/docker/sbx-releases/issues/228)) | 2026-12-20 |
| Recent `sbx` versions (0.53, 0.54) refuse to start if storage is not on an NTFS volume. ReFS, including a Windows Dev Drive, is rejected | Report ([sbx-releases issue 905](https://github.com/docker/sbx-releases/issues/905), a user's account) | 2026-12-20 |
| Workaround passed around by users: a folder junction from `%LOCALAPPDATA%\DockerSandboxes\sandboxes` to another drive. One user reported it working in mid-2026, with the SSH config unreadable through it, and suggested putting the junction one level down at `sandboxes\state`. Another reports junctions stopped working from 0.46; that report involved a ReFS drive. A junction on only part of the tree fails with "path escapes from parent" | Report (issues 228 and 905) | 2026-12-20 |
| `SANDBOXES_STORAGE_ROOT` was added in `sbx` 0.29.0 and is seen in use on macOS with an external disk. Two daemons with different roots under one user conflict. Nothing found shows it working, or not, on Windows | Report ([sbx-releases issue 972](https://github.com/docker/sbx-releases/issues/972)) + Docs (FAQ) | 2026-12-20 |
| `sbx diagnose` checks the state directory and its free space. `sbx df` shows what sandboxes use | Docs ([troubleshooting](https://docs.docker.com/ai/sandboxes/troubleshooting/)) | 2026-12-20 |
| A sandbox's disk sizes are set at creation: `DOCKER_SANDBOXES_ROOT_SIZE` for the root disk and `DOCKER_SANDBOXES_DOCKER_SIZE` for the Docker data disk | Docs (same page) | 2026-12-20 |
| Moving sandbox storage to an NTFS drive on H's desktop, by the variable or by a junction, with H's `sbx` version | **Not tested**. Roadmap C10 | |
| Whether sandboxes come back by themselves after Windows restarts | **Not tested** | |

## Orca

| Fact | How we know | Checked |
|---|---|---|
| Orca runs each agent in its own git worktree | Docs (_link not kept_) | 2026-12-20 |
| Docker documents adding a sandbox to Orca as an SSH target: host `NAME.sbx`, user `_default_user_` | Docs (_link not kept_) | 2026-12-20 |
| Orca has remote servers (beta). On Windows the desktop app is the server; there is no background-service mode | Docs (_link not kept_) | 2026-12-20 |
| Orca Mobile exists for Android as an APK installed by hand | Docs (_link not kept_) | 2026-12-20 |
| Orca's Bitbucket Cloud support is limited to showing PR status | Report (issue in Orca's repo, _link not kept_) | 2026-12-20 |
| The Mac's Orca, connected to the desktop's Orca, can drive a sandbox that is an SSH target of the desktop | **Not tested**. The biggest open risk in remote access | |
| Orca's Tasks page reads from four sources only: GitHub, GitLab, Linear and Jira. A worktree can be created from a task and stays linked to it. The phone app shows tasks from those sources too | Docs (Orca's docs and README change) + Report | 2026-12-20 |
| Orca's Jira source also works with a self-hosted Jira server | Report (issue on Orca's repo) | 2026-12-20 |
| Orca cannot yet take tasks from any other tracker. A plugin route is proposed in [pull request 26282](https://github.com/stablyai/orca/pull/26282), open since 2026-10-07 with no maintainer reply when read. A request to add It's a Plan as a source also exists | Docs (Orca's repo) | 2026-12-20 |
| Orca and GitHub's phone app show the new issue status | **Not tested** | |

## Tailscale

| Fact | How we know | Checked |
|---|---|---|
| The Personal plan is free for non-commercial use | Docs (_link not kept_) | 2026-12-20 |

## The lotus-workspace repo

Read from H's local clone on 2026-12-20. Nothing was changed.

| Fact | How we know |
|---|---|
| A WordPress block theme. The tracked artifact is the theme under `public_html/wp-content/themes/`; WordPress core, config and uploads are git-ignored | Seen |
| `CLAUDE.md` says there is no build, lint or test tooling, and that the theme is frozen | Seen |
| There is no `AGENTS.md` | Seen |
| `.claude/settings.json` enables the `superpowers` plugin. `.claude/agents/` holds 12 role files | Seen |
| `lotusdocker/` is the old sandbox: one container with Apache, PHP 8.3, MySQL, wp-cli, Playwright and Claude Code; the site on `localhost:4040` | Seen |
| The `origin` remote uses SSH. The old agent committed as `lotus-agent <agent@sandbox.local>` | Seen |
| `docs/` holds 20 files in `phases/` (frozen plans, one addendum, two hand-off notes), 27 dated retros, 6 SEO log entries, 11 page content docs, a 35 KB design bible and a deploy runbook. The largest retro is 88 KB | Seen |
