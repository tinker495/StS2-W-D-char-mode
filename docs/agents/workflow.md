# Repository Work

## Scope and Settled Decisions

- Treat explicit user requirements, corrections, and earlier answers as settled decisions, including during design interviews. Preserve the request's other values and constraints.
- Ask only about unresolved choices whose alternatives would materially change the outcome. Once the required facts are available and every material decision is settled, summarize the result and continue work already authorized by the user's request. A skill's generic final-confirmation step does not reopen settled choices.
- A design-only request ends with the agreed design and its requested documentation. Invoking a skill alone does not authorize implementation or expand the task's scope.

## Complete Requested Work

Apply this procedure to implementation, asset delivery, and requests to create or update a PR, including ordinary requests such as "open a PR". Keep it within the user's requested action. For a PR-body-only request, use the supplied change and available evidence and identify unexecuted verification accurately.

1. Reconcile the current request and settled decisions with the final diff. Account for each requested behavior, card, image or other deliverable in its product files and actual entry points. Keep this working list in task context. Use the existing issue, design or asset record when a shared record is needed.
2. Resolve the actual owner and read the applicable topics in [CODING_STANDARDS.md](/CODING_STANDARDS.md). Compare the affected implementation with those conventions and its canonical specification. Inspect judgement-based requirements such as ownership of card behavior and cross-character coupling directly, and fix in-scope violations found during the work. A successful build or valid filename establishes only the conditions its check covers.
3. For artwork application, reuse the user's existing selection/application authority. Match every requested asset to its model or native visual owner, selected pixels, runtime file and current mapping record. Trace the actual resource selection through inheritance, overrides, resource lookup and fallback, including import/scene references where relevant. Resolve an omitted runtime file or an override selecting another image before reporting the requested application complete. Use the existing [asset delivery procedure](/.agents/skills/character-asset-pipeline/workflow.md#delivery-and-completion-records) for asset records, packaging and loading observations.
4. Select existing checks for the affected changes using the entry points below and the relevant test specifications. Use a command that includes the needed checks and reuse its results for the same inputs. Follow [test ownership](test-ownership.md) when a check fails or a specification conflicts with the request.

   | Affected work | Existing entry points |
   |---|---|
   | Tracked documentation, links, resource references, packaging policy and PNGs | `dev.ps1 verify` runs the five Python static gates: tracked references (`scripts/check_tracked_references.py`), `docs/` artifact and duplicate checks (`scripts/check_docs_artifacts.py`), install-package `.import` tiers/resolution ceilings/boundaries/reachability (`scripts/check_install_package.py`), runtime card PNG dimensions/opacity (`scripts/check_card_portraits.py`), and low-alpha transparent-black PNG pixels (`scripts/check_png_alpha.py`). |
   | C# implementation | `dev.ps1 build` includes those five checks and the `Debug` C# build. `dev.ps1 check` is the existing locked-restore build route. |
   | Runtime images, scenes or localization | For new or re-tiered PNGs, run `dev.ps1 import` → `python -X utf8 scripts/check_install_package.py --sync-params` → `dev.ps1 import` → `git add`. Then run the checks above and `dev.ps1 publish` (defaults to `Release` 3-file bundle + Stage 2 `scripts/check_pck_package.py` allowlist/provenance gate and size report), followed by the applicable loading observations. Follow [install-package.md](/docs/conventions/packaging/install-package.md) and the existing deployment procedure when installation is requested. |
   | Card previews, API lookup or animation | Use the applicable existing commands and specifications linked from [development tools](/docs/development-tools.md) and the affected topic. |

5. For conditions beyond mechanical validation, perform the comparison in the current task. Check request completeness against the final diff, conventions against the affected code, and artwork mappings against the resource selection. Record the relevant type/member, path or specification and the observation supporting the result. Correct omissions within the authorized scope. An agent's inspection and image review have the authority defined by the original request and existing approval rules.
6. When a tool or dependency is unavailable, continue the checks and source/resource inspection possible in the current environment. Report the unavailable command, concrete reason and the limits of the evidence obtained. Keep the user's requested PR action within its existing authorization. An environment limitation alone adds neither a separate verification environment nor a mandatory Draft stage. Actual failing checks and specification conflicts follow their existing rules.
7. Associate verification and inspection results with the final change. Record the commit when available and describe relevant working-tree changes. If code, artwork, mappings or other inputs change after a check, refresh the affected verification and conclusions. Reuse existing packaging and observation diagnostics, and keep enough command/input/result information in the PR for readers without local logs.
8. Before the final response or requested PR action, inspect the final diff for missing deliverables, unrelated changes and stale mappings. For an existing PR, reconcile review findings with the final change and record the correction, supported rebuttal or unresolved issue. Report requested outcomes, actual checks and direct inspection, remaining failures and unexecuted verification accurately. Execute the authorized PR action after this preparation. A body-writing request uses the final change and available evidence within that scope.

## Read Within an Output Budget

- Use `git ls-files` to locate tracked files. For a topic index, open only the requested topic and its necessary dependencies; keep API references and inventories separate from routine production reads. Use PowerShell `Select-String` to select headings or symbols within a longer reference, then retrieve the relevant UTF-8 line range.
- Reuse instructions already read in this session. Reread only changed sections or context that is no longer available.
- Resolve each skill once: honor an explicit user-provided path; for named dependencies, use the invoking skill's source (repository or plugin). Keep the resolved paths in task context and reuse their content. Consult another installed copy only when the selected source is unavailable.
- Parallelize independent reads, but budget their combined output below the tool response limit. Narrow each result before printing it; do not concatenate several complete long files into one response.
- For tool discovery, return matching tool names first, then inspect the selected tool's description. Keep unrelated descriptions out of the lookup output.
- If output is truncated, retrieve the missing selected range before making a decision that depends on it. Expand to adjacent sections only when a dependency requires them.

## Fact Finding and Delegation

- Resolve small local lookups directly with bounded searches and reads, including when an invoked skill prescribes delegation. Delegate substantial independent investigations when doing so reduces latency or context load.
- Give each agent a non-overlapping question and require source locations plus the relevant observations. Work on separate questions while it runs.
- Reuse returned evidence; reopen its sources only to resolve a concrete gap or contradiction. A running investigation is a prerequisite only for decisions that depend on its findings.

## Local Shell and Automation Language

- **Python-first for mechanical automation:** Write pre-commit, CI, and mechanical automated verification scripts in Python (standard library preferred; reuse Pillow, NumPy, and OpenCV when pixel decoding is required). Invoke Python checks with `-X utf8` on Windows consoles. Reserve PowerShell for local Windows/MSBuild/MegaDot entry wrappers and retained interactive host utilities (`dev.ps1`, `scripts/dev-workflow.ps1`, `scripts/rebase.ps1`, `scripts/observe.ps1`, `scripts/inspect-game-api.ps1`, `scripts/test-card-previews.ps1`, and interactive `asset-pipeline.ps1` subcommands).
- Run local PowerShell entry points through `dev.ps1` or `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass` (Windows PowerShell 5.1). Non-interactive execution exposes missing parameters immediately. The [rig-c wrapper](rig-c-local.md#windows-invocation) needs the PowerShell call operator to preserve native flags.
- Use `Get-Command pwsh,rg -ErrorAction SilentlyContinue` before relying on host-specific tools. A desktop runtime can add them to its own PATH. Use `git ls-files` and `Select-String` for portable repository searches.

- Pipe multiline or quote-heavy Python through a single-quoted PowerShell here-string (`@' ... '@ | python -B -`, with the closing `'@` at column 1) instead of `python -c` to avoid PowerShell 5.1 quoting hazards.
- Serialize edits to the same file on Windows; parallel writes to one path trigger `user-mapped section open` file-lock errors.

## Temporary Observations

Run one-off PowerShell reproductions through `dev.ps1 observe -ScriptPath <temporary-script>`. Keep preparation and execution in the same script so setup errors stop the run and are recorded. Invoke native tools through the shared `Invoke-RecordedCommand` helper to enforce exit codes and retain logs. Follow the script contract and evidence format in [development tools](/docs/development-tools.md#임시-검증-실행).

Keep temporary scripts outside formal test directories and do not commit them. Their results are observations, not changes to product acceptance criteria; follow the root test ownership rules.

## PR Evidence

Create PR-only screenshots, comparison renders, evidence notes, and one-off render scripts under the ignored `artifacts/pr-<task>/` directory from the start. Keep product assets and reusable specifications in their normal tracked locations. Attach PR evidence directly to the PR when upload is available, or show local artifacts in the completion report. Apply the [shared documentation rules](/AGENTS.md#shared-documentation) when describing the applied change in tracked Markdown.

Before staging, confirm that each PR-only output is ignored with `git check-ignore -- <path>` and that `git ls-files -- <path>` returns no entries. Stage explicit product and documentation paths. For human-facing procedures, see [development tools](/docs/development-tools.md#pr-자료-보관).

## Local Artifacts Retention

The ignored `artifacts/` directory has a **5 GiB** automatic retention cap (`5.0 GiB` trigger → `3.5 GiB` target watermark, overridable via `STS2WD_ARTIFACTS_MAX_GB` or `--max-gb` / `--target-gb`).

- **Automatic enforcement:** `dev.ps1` (`build`, `check`, `import`, `editor`, `anim`, `card-tests`, `publish`, `deploy`), `scripts/observe.ps1`, `scripts/inspect-game-api.ps1`, and `scripts/check-rigc-package.ps1` automatically call `scripts/prune_artifacts.py --auto` via `Invoke-ArtifactsBudgetPrune` in [dev-workflow.ps1](/scripts/dev-workflow.ps1).
- **Standalone runs:** After running tools outside `dev.ps1` (such as direct `rigc render` or `scripts/check_rigc_seams.py`), delete superseded intermediate passes and run `python -X utf8 -B scripts/prune_artifacts.py --auto` or `dev.ps1 prune`.
- **Protected entries:** `artifacts/.gdignore`, `artifacts/mods/Sts2WD/`, any directory containing `artifacts/<dir>/.keep`, active `--protect` targets (and their enclosing run directory), entries modified within the 60-second active-write grace window in `--auto` mode, and the newest 2 `local-install-backup-*` plus newest 3 `packaging-*` entries under `artifacts/runtime/<entry>/`.
- **Eviction order:** Tier 1 ephemeral runs, logs, renders, old backups, and ad-hoc experiment directories oldest first → older `artifacts/pr-<task>/` directories oldest first → oldest unpinned children inside an oversized active `artifacts/pr-<task>/` directory before considering whole-directory removal.
- **Manual inspection and cleanup:** `dev.ps1 prune -Status`, `dev.ps1 prune -DryRun`, `dev.ps1 prune`, or `python -X utf8 -B scripts/prune_artifacts.py --force --target-gb <GiB>`.

## Toolchain and Pipeline Updates

- **Mandatory artifact refresh:** Whenever an authoring, compilation, or verification tool (such as the local `rig-c` packages or conversion scripts) is updated, sync bundled agent skills where applicable (`rigc skills install --copy`) and rebuild all existing tracked outputs produced by that tool (`dev.ps1 anim`, `--sync-params`, `dev.ps1 import`) in the same change before running verification.
- **No permanent legacy islands:** When the repository adopts a new standard asset or runtime pipeline (such as [ADR-0008](/docs/adr/0008-native-spine-rigs-and-artifact-refresh.md)'s native `SpineSprite` target), migrate existing characters alongside or ahead of new character rollouts through explicit dependency-ordered issues rather than leaving earlier characters permanently on a superseded pipeline.

## Rebase and Verify

For a rebase request, inspect the branch and working tree, then fetch the requested remote target. Start with `dev.ps1 rebase -Upstream <target>` from the repository root; the default target is `origin/main`. Git requires a clean working tree. Preserve user changes and follow the session's existing authority for committing or stashing them.

The command preserves commit order and appends one final invocation of the repository's pre-commit hook to Git's rebase todo. That hook owns reference validation and the C# build. Git retains the pending check across conflicts and reschedules it after failure, even if the wrapper is absent from an intermediate commit.

- For a content conflict, resolve it within the authorized scope, stage the resolved files, and run `git rebase --continue`.
- For a failed final check, investigate and fix the implementation or documentation. Incorporate the fix into the rebased commit, then run `git rebase --continue` to rerun the queued check. Preserve protected tests and validation criteria.
- For an ordinary rebase started without this command, run `git -c core.hooksPath=.githooks hook run pre-commit` after Git finishes. The wrapper cannot retrofit its check into an already-running rebase.
- Report completion only when the final check succeeds, no rebase remains in progress, the requested target is an ancestor of HEAD, and the working-tree state is accounted for. Report unresolved failures separately and continue authorized fixes rather than equating rewritten commits with validated work.

Git can create rewritten commits before a failed final check; the check prevents this workflow from completing successfully, not the creation of every intermediate commit. The command does not fetch, push, or automatically stash changes.

## Shared Deployment Records

[Deployment status](/docs/deployment-status.md) owns cross-character game installation records and the verification performed for each installation. State the environment and verification scope for each deployment. Keep standalone packaging and trial results in the task report. Character asset guides own their runtime file mappings and link to the shared record.

## GitHub CLI

Issues, PRs, and CI queries target `tinker495/StS2-W-D-char-mode`.

- Run from the repository root. If `gh` is not on `PATH`, use `& ./.tools/gh/bin/gh.exe` in PowerShell.
- Pass `--repo tinker495/StS2-W-D-char-mode` for issue, label, and PR commands.
- Use the existing `gh` login, Git Credential Manager credentials on this PC, or the process environment variable `GH_TOKEN`. Pass tokens only within the process; never print them or save them to files.
- Write multiline bodies to a temporary UTF-8 file and pass `--body-file <path>`.
- Write human-facing issue, PR, and review content in Korean per [AGENTS.md](/AGENTS.md), keeping CLI arguments and identifiers unchanged.

## Spec Review

- Treat explicit user requirements and corrections as spec evidence, even when no separate spec file exists. Read the original issue or design document for context, and carry the user's newer settled decisions into the review when older documents disagree.
- Use [GLOSSARY.md](/GLOSSARY.md) for project domain terminology and [docs/adr/](/docs/adr/) for design decisions. When a proposal conflicts with an existing ADR, identify that ADR and explain the conflict.
- When reviewing named base-game effects, apply [ADR-0001](/docs/adr/0001-reuse-base-game-effects.md) to the effect name, original type, and described behavior. Include source evidence identifying the original type, member, version, and behavior; check for contradictions within the requirements as well as between the requirements and implementation.
- Include these sources and settled decisions in any delegated spec review so the reviewer can distinguish an unresolved conflict from a choice the user has already made.
