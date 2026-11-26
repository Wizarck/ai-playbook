---
schema: runbook/v1
slug: onboard-new-project
description: Attach a new repo to the ai-playbook (submodule pin, dispatcher routers, MCP config, SessionStart hook, propagation, Profile A/B enforcement).
audience: developer
estimated_time: 10-15 min (Profile A adds ~5 min for CodeRabbit install)
last_validated: "2026-05-25"
---

# Onboard a new project to the playbook

## Outcome

The new repo has:

- `.ai-playbook/` submodule pinned to the latest release.
- `AGENTS.md` (v1 dispatcher), `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/00-dispatcher.mdc` routers.
- `mcp-servers.project.yaml` with a Hindsight bank assigned.
- `.claude/settings.json` with the SessionStart hook auto-fired.
- `.mcp.json` + `.gemini/settings.json` rendered from the 3-layer merge.
- `.gitignore` extended with playbook entries.
- Git hooks wired through `scripts/git-hooks/`: the pre-commit chain (schema, secrets, verdict, drift) on commit, the skills sync on checkout and merge.
- `~/.ai-playbook/projects.yaml` updated for local path resolution.
- GitHub Project board with the canonical Status schema (and, for Profile A, branch protection + CodeRabbit + merge queue).

A Claude Code session at the repo root then auto-recalls from Hindsight bank `<project>` at startup and recognises the universal specs via inheritance. Submodule bumps are pulled by the consumer at its own pace (Dependabot / Renovate / manual `git submodule update`) per the v0.19.0 pull-model contract.

> **Lossless adoption (≥ v0.19.21).** If the repo already had a `CLAUDE.md`,
> `AGENTS.md`, or other files the templates overwrite, `bootstrap` captures each
> one as a **BASE snapshot** under `.ai-playbook-state/backups/` before writing the
> template, and prints which files it preserved. Nothing is lost on adoption — the
> originals are restorable (`restore_base`). For dispatcher files, run
> `python -m scripts.curate --dry-run` (then `--yes`) to absorb your prior prose
> into `AGENTS.md` §1/§4/§8 — the renderer is template-authoritative, so consumer
> prose is re-injected through `curate`/`project_meta`, not preserved in place.
>
> **Pre-existing `.mcp.json` (≥ v0.19.22).** If the repo already had an inline
> `.mcp.json`, run `python .ai-playbook/scripts/mcp/render.py --absorb` once.
> Tenant instances (`<server-type>-<tenant>`, e.g. `google-workspace-jane`) are
> migrated into your local personal layer (`~/.config/mcp-servers.yaml`); every
> other server is **reported, not written** — add genuinely-shared ones to the
> committed `mcp-servers.project.yaml` by hand. Nothing personal can land in a
> committed file. Add `--dry-run` to preview first.

### Overview — bootstrap dependency graph

```mermaid
flowchart TD
    S1["§1 — Decide bank<br/>+ choose profile"] --> Profile{"Profile<br/>A or B?"}
    Profile -->|public + OSS<br/>(full enforcement)| ProfileA["Profile A"]
    Profile -->|private<br/>(convention-based)| ProfileB["Profile B"]

    ProfileA --> S2
    ProfileB --> S2

    S2["§2 — Create GH repo<br/>(skip if already exists)"] --> S3["§3 — Run bootstrap.py<br/>(submodule + templates + hooks)"]
    S3 --> S4["§4 — Fill manual<br/>placeholders in AGENTS.md<br/>+ schema_validate"]
    S4 --> S5["§5 — Commit + push project"]
    S5 --> S6["§6 (optional) —<br/>Dependabot / Renovate<br/>for submodule bumps"]
    S5 --> S7["§7 — Bootstrap GH Project board<br/>--profile auto"]

    S7 --> ProfileBranch{"profile<br/>auto-detected"}
    ProfileBranch -->|Profile A| PA["branch protection<br/>+ repo settings<br/>+ .coderabbit.yaml<br/>+ canonical Status schema"]
    ProfileBranch -->|Profile B| PB["repo settings only<br/>+ canonical Status schema<br/>(branch protection N/A on Free)"]

    PA --> S9["§9 — Install CodeRabbit<br/>GitHub App<br/>(Profile A only)"]
    S9 --> S10["§10 — Configure<br/>AIPLAYBOOK_GOD_MODE secret<br/>(Profile A only)"]
    S10 --> S11
    PB --> S11["§11 — Verify SessionStart hook<br/>(Hindsight bank auto-recall)"]

    S11 --> S12["§12 (optional) —<br/>Copy auto-transition<br/>+ dep-check<br/>+ coderabbit-fallback workflows"]
    S6 -.-> S12

    classDef profileA fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef profileB fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef decision fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef optional fill:#f5f5f5,stroke:#757575,color:#424242,stroke-dasharray: 5 5
    class ProfileA,PA,S9,S10 profileA
    class ProfileB,PB profileB
    class Profile,ProfileBranch decision
    class S6,S12 optional
```

Dependencies: §7 requires §5 (project must be pushed before the GH Project board can attach to it); §9 requires §7 (CodeRabbit installs on top of the `.coderabbit.yaml` written by `bootstrap_gh_project.py --profile auto`); §10 requires §7 (CI workflows need the board for status updates). §6 and §12 are independent opt-ins.

## When to use this

You are about to create (or have just created) a repo and want it to inherit from the playbook. Skip when:

- The repo already has `.ai-playbook/` and `AGENTS.md` — use the daily flow instead.
- The repo will not consume any playbook contract (rare; usually a third-party fork).

## Prerequisites

- `git --version` and `python --version` (3.11+) report success.
- `pipx list | grep pre-commit` shows pre-commit installed.
- `gh auth status` shows authenticated.
- Write access to the new repo and the ai-playbook repo.

## Steps

### 1. Decide the bank name and the profile (before bootstrap)

The bank defaults to `<project-name>` lowercased (per [Concept: memory-hierarchy](../concepts/memory-hierarchy.md)). Override only when sharing a bank deliberately.

Choose Profile A or B per [Concept: release-management](../concepts/release-management.md):

| Visibility | Profile | GH plan | Branch protection | CodeRabbit | Merge queue |
|---|---|---|---|---|---|
| `public` | A | Free OK | enabled | free unlimited | enabled |
| `private` | B | Free OK | needs Pro/Team | paid only | unavailable on Free |
| `private` | A | Pro/Team ($4+/mo) | enabled | paid only | Team+ |

Rule of thumb:
- OSS-friendly license + no IP secret → public + Profile A (cost 0, full enforcement).
- Privacy non-negotiable, solo developer → private + Profile B (convention-based).
- Privacy + multi-dev → private + Pro/Team + Profile A.

Document the decision in `docs/hitl-gates-log.md` of the consumer.

### 2. Create the repo on GitHub (if it does not exist)

```bash
gh repo create <owner>/<project-name> --private --clone
cd <project-name>
git commit --allow-empty -m "chore: initial commit"
git push -u origin master
```

If the repo already exists with history, `cd` into its working tree and skip to step 3.

### 3. Run `bootstrap.py` from the playbook

```bash
cd <workspace>/<project-name>

python <playbook-checkout>/scripts/bootstrap.py <project-name> \
    --owner <your-email> \
    --path .
```

Flags:

| Flag | Purpose |
|---|---|
| `<project-name>` (positional) | Slug. `[a-zA-Z0-9][a-zA-Z0-9_-]*`. Bank is `<project-name>` lowercased. |
| `--owner` | Email for AGENTS.md frontmatter. Defaults to `$GIT_AUTHOR_EMAIL` or `git config user.email`. |
| `--path .` | Where to write. Defaults to `<cwd>/<project-name>`. Pass `.` when the repo already exists. |
| `--personal` | For personal repos only. Marks `personal: true`; loads the personal add-on if configured. |
| `--dry-run` | Simulate without writing. Recommended on first pass. |
| `--from-config PATH` | Apply a config bundle exported from `config-ui/` after the base bootstrap. Mutates `rules-toggle.json` + the feature state files (`caveman.json` / `graphify.json` / `ponytail.json`, each via its own CLI) + `feature-flags.env`. See [Concept: ai-playbook-config](../concepts/ai-playbook-config.md) and [Runbook: use-config-ui](use-config-ui.md). |

The run opens with `→ Bootstrapping project '<project-name>'` and closes with
`✅ Bootstrap complete. Next steps:`. In between it reports the submodule, the
template copy, the skills mirrors, pre-commit, and a validate-only drift report
(`→ ai-playbook-check`). The pin comes from the playbook's `VERSION` file at the
time you run it.

Expect around half a minute, and roughly 3300 new files in your repo. That
number surprises people: about 99 % of it is the same 86 skills written into
three mirrors (`.claude/`, `.gemini/` and `skills/`) so every host finds them
where it looks. Your own tree gains 11 workflow files, 6 scripts, and one file
each for the dispatcher, the routers and the tool config.

Bootstrap also writes outside the target directory: it registers the project in
`~/.ai-playbook/projects.yaml`, and leaves `.ai-playbook-state/` plus an
`applied-config.json` for the reconcile step.

Then wire the git hooks, once per clone:

```bash
bash scripts/install-playbook-hooks.sh
```

It adds the `pre-commit` and `commit-msg` shims to `scripts/git-hooks/` if they
are missing, points `core.hooksPath` there and runs the first skills sync. The
shims run your `.pre-commit-config.yaml` hooks and replace `pre-commit
install`, which refuses to run once `core.hooksPath` is set. Commit
`scripts/git-hooks/` so every clone and worktree gets them.

### 4. Fill the manual placeholders in AGENTS.md

Bootstrap leaves 4 placeholders unsubstituted (human-fill required):

```bash
grep -nE "\{\{[A-Z_]+\}\}" AGENTS.md
```

| Placeholder | What to write |
|---|---|
| `{{ONE_TO_THREE_LINES_ABOUT_THE_PROJECT}}` | §1 identity — what the project IS in 1-3 lines. |
| `{{ACTIVE_OPENSPEC_CHANGE_OR_NONE}}` | §3 active work — `none (bootstrap)` is fine at start. |
| `{{PROJECT_SPECIFIC_RULES_NOT_DUPLICATING_PLAYBOOK}}` | §4 hard rules — yours, not the playbook's. |
| `{{NONE_OR_EXPLICIT_OVERRIDES_WITH_RATIONALE}}` | §7 overrides — `None.` by default. |
| `{{EMPTY_FILL_AS_YOU_LEARN}}` | §8 gotchas — empty by default. |

Validate:

```bash
python .ai-playbook/scripts/schema_validate.py AGENTS.md
# Expected: ✅ AGENTS.md valid against schema agents-md/v1
```

### 5. Commit + push the project

```bash
cd <workspace>/<project-name>
git add .
TAG="v$(cat .ai-playbook/VERSION)"
git commit -m "chore: bootstrap <project-name> via ai-playbook $TAG"
git push
```

### 6. (Optional) Configure submodule-bump automation

If you want automated bump PRs each time the playbook tags, add a Dependabot or Renovate config in the new repo. Example Dependabot:

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "gitsubmodule"
    directory: "/"
    schedule: { interval: "weekly" }
```

Otherwise, bump manually with `cd .ai-playbook && git fetch && git checkout vX.Y.Z` whenever you decide to absorb a new release.

### 7. Bootstrap the GitHub Project board + Profile A/B enforcement

Create the GH Project (if it does not exist):

```bash
gh project create --owner <owner> --title "<project-name>"
gh project list --owner <owner>   # take the resulting number, e.g. 5
```

Even when Jira is the primary tracker, the GH Project still hosts the roadmap view + canonical Status schema.

Run the bootstrap (idempotent — safe re-run):

```bash
cd <workspace>/<project-name>
python -m scripts.bootstrap_gh_project \
    --owner <owner> --project-number <N> \
    --repo <owner>/<project-name> \
    --profile auto \
    --visibility private   # only when not yet set
```

`--profile auto` detects visibility via `gh repo view` and applies:

- **Profile A (public)**: branch protection (1 review, 5 universal checks), repo settings (auto-merge=on, squash-only, delete-branch-on-merge), `.coderabbit.yaml` from template.
- **Profile B (private)**: only repo settings; emits a notice that branch protection is unavailable on GH Free private.

Both profiles add the canonical schema: Status (5 options) + Risk + P&L impact + Branch + Base SHA.

### 9. Install the CodeRabbit GitHub App (Profile A only)

CodeRabbit is free unlimited on OSS repos. It reviews every PR using the path-instructions in `.coderabbit.yaml`.

1. Visit <https://github.com/marketplace/coderabbitai>.
2. "Set up plan" → "CodeRabbit Free for Open Source".
3. Account: **`<your-org>`** · Repository access: **"Only select repositories"** → mark the new repo.
4. "Install & Authorize".

On the first PR, CodeRabbit comments automatically. The worker AI must read and respond to its comments before requesting Gate F (per [Concept: release-management](../concepts/release-management.md)).

Skip if the repo stays private or if CodeRabbit is not wanted. The §4.5 contract degrades to self-review (Profile B fallback, see [Runbook: coderabbit-fallback](coderabbit-fallback.md)).

### 10. Configure the `AIPLAYBOOK_GOD_MODE` secret (Profile A only)

Only needed when a workflow clones a submodule that is private. The playbook repo itself is public, so `actions/checkout` reaches it without a token:

```bash
gh secret set AIPLAYBOOK_GOD_MODE -R <owner>/<project-name> --body "<your-pat>"
```

The PAT requires scope `Contents: read` on each private submodule the workflow clones. Without it, `actions/checkout@v4` with `submodules: true` fails with `404 Repository not found`.

### 11. Verify the SessionStart hook

Launch a Claude Code session in the repo:

```bash
cd <workspace>/<project-name>
claude  # or whatever launches Claude Code
```

After ~30-60 seconds (cold recall) `.claude/injected-context.md` should appear with results from bank `<project-name>`. Empty on first run is normal — the bank is created lazily.

### 12. (Optional) Copy auto-transition + dep-check + coderabbit-fallback workflows

When the consumer uses the slicing graph actively (Wave 0 sequential + Wave N parallel):

```bash
cp .ai-playbook/templates/new-project/.github/workflows/project-status.yml.tmpl \
   .github/workflows/project-status.yml
cp .ai-playbook/templates/new-project/.github/workflows/dep-check.yml.tmpl \
   .github/workflows/dep-check.yml
cp .ai-playbook/templates/new-project/.github/workflows/coderabbit-fallback.yml.tmpl \
   .github/workflows/coderabbit-fallback.yml
```

Configure:

- Secret `PROJECT_AUTOMATION_TOKEN`: PAT with Project read+write.
- Variable `PROJECT_OWNER`: `<your-org>` (your GitHub user or org login).
- Variable `PROJECT_NUMBER`: `<N>` from step 8.

`project-status.yml` auto-transitions items from Blocked → Todo when their deps are Done. `dep-check.yml` (opt-in hard gate) blocks a slice's PR if its deps are not Done. `coderabbit-fallback.yml` (v0.9.0+) posts a self-review checklist when CodeRabbit is unavailable AND §4.5 is empty. It posts with `secrets.GITHUB_TOKEN`; its submodule checkout uses `secrets.AIPLAYBOOK_GOD_MODE` (§10) when set and falls back to `github.token`, enough while the playbook repo is public. A copy made before v0.24.2 references an invalid secret name and fails on every PR: re-copy the template, or set its `token:` line to `${{ secrets.AIPLAYBOOK_GOD_MODE || github.token }}`.

`bootstrap_gh_project.py --profile auto` (v0.9.0+) copies `coderabbit-fallback.yml` automatically; the manual `cp` is for consumers skipping the bootstrap script.

## Verification

End-to-end checks:

```bash
python .ai-playbook/scripts/schema_validate.py AGENTS.md       # AGENTS.md valid
python .ai-playbook/scripts/mcp/validate.py --consumer-root .  # MCP config valid
python .ai-playbook/scripts/check_mcp_drift.py --consumer-root .  # No drift
python .ai-playbook/scripts/doctor.py                          # Full suite
```

All four must end in success. Each script prints a `FIX:` line on failure with the exact remediation.

## Troubleshooting

### Symptom: bootstrap exits with `bank not allowed`
**Cause**: the requested `--bank-id` is reserved or already claimed by another project.
**Fix**: pick a different bank name, or share an existing bank deliberately. Edit `mcp-servers.project.yaml` and `.claude/settings.json` after bootstrap to point at the chosen bank.

### Symptom: schema_validate fails with "unsubstituted placeholder"
**Cause**: AGENTS.md still has `{{PLACEHOLDER}}` literals.
**Fix**: `grep -nE "\{\{[A-Z_]+\}\}" AGENTS.md` and fill each one per step 4.

### Symptom: `pre-commit install` fails with "Cowardly refusing to install hooks with `core.hooksPath` set"
**Cause**: `scripts/install-playbook-hooks.sh` set `core.hooksPath`, so git ignores `.git/hooks/` and pre-commit will not write there.
**Fix**: nothing to install. The `pre-commit` and `commit-msg` shims in `scripts/git-hooks/` run the chain; drop `pre-commit install` from setup scripts and Makefiles. If the shims are missing (a consumer bootstrapped before v0.24.2), copy the installer again (diff it first if you customised your copy) and re-run it:
```bash
cp .ai-playbook/templates/new-project/scripts/install-playbook-hooks.sh.tmpl scripts/install-playbook-hooks.sh
bash scripts/install-playbook-hooks.sh
git add scripts/install-playbook-hooks.sh scripts/git-hooks/
```

### Symptom: a commit prints `warn: pre-commit hook skipped: pre-commit not found on PATH`
**Cause**: neither `python -m pre_commit` nor a `pre-commit` executable is reachable from the hook, so the commit went through unchecked.
**Fix**: `pipx install pre-commit` (or `python -m pip install pre-commit`), then check what went in unchecked with `pre-commit run --all-files`.

### Symptom: a prompt or tool call is refused with `ai-playbook hook: Python 3.11+ not found`
**Cause**: every hook the playbook seeds resolves its own interpreter (`python3`, then `python`, the first that runs and reports 3.11+). None of them did on the `PATH` Claude Code was started with, so the hook exits 2 rather than silently doing nothing, as a bare `python` (exit 127) used to. A `python3` that is older than 3.11, or a Windows Store stub, is skipped on purpose.
**Fix**: install Python 3.11+ (`brew install python@3.12`, `uv python install 3.12`, python.org), make sure `python3 --version` or `python --version` prints 3.11+ in the shell that launches Claude Code, and restart Claude Code. See [claude-settings](../rules/claude-settings.rule.md) §Interpreter resolution.

### Symptom: SOPS path mismatch on the SessionStart hook
**Cause**: the repo is not co-located with `project-d/` where the canonical CF Access creds live.
**Fix**: edit `.claude/settings.json` and replace
```
"command": "sops exec-env ../project-d/secrets/secrets.env -- python ..."
```
with an absolute path: `"command": "sops exec-env /absolute/path/to/your/secrets.env -- python ..."`. Or export the env vars in the shell profile and drop the `sops exec-env` wrapper.

### Symptom: CI submodule clone fails with `404 Repository not found`
**Cause**: `AIPLAYBOOK_GOD_MODE` secret missing or PAT lacks `Contents: read` on the playbook + skills repos.
**Fix**: rotate per [Runbook: rotate-secrets](rotate-secrets.md), confirming the PAT has both repos in scope.

### Symptom: rollback — something went wrong and the bootstrap must be undone
**Fix**:
```bash
cd <workspace>/<project-name>
git rm -rf --cached .ai-playbook
rm -rf .ai-playbook AGENTS.md CLAUDE.md GEMINI.md .claude .cursor .mcp.json .gemini mcp-servers.project.yaml
# Edit .gitignore by hand if it carries playbook entries you want to keep.
```

## Related

- [Runbook: release](release.md) — when the playbook cuts a release, consumers pull at their own pace (v0.19.0+ pull model).
- [Runbook: hindsight-retain](hindsight-retain.md) — how to write lessons to the project's bank.
- [Runbook: coderabbit-fallback](coderabbit-fallback.md) — Profile B self-review when CodeRabbit is unavailable.
- [Runbook: rotate-secrets](rotate-secrets.md) — SMTP / Atlassian / dev `GITHUB_TOKEN` rotation.
- [Runbook: git-worktree-bare-setup](git-worktree-bare-setup.md) — alternative layout for projects that want per-branch worktrees.
- [Concept: memory-hierarchy](../concepts/memory-hierarchy.md) — bank naming convention.
- [Concept: release-management](../concepts/release-management.md) — Profile A/B and AI-reviewer §4.5.
- [Concept: session-start-hook](../concepts/session-start-hook.md) — hook wiring + degradation path.
