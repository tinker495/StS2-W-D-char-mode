---
name: build-install
description: Build this repository's mod on Windows and install it into local Slay the Spire 2. Use when asked to patch the game with the current branch or reinstall the mod.
---

# Build and Local Installation

Use the repository-root `dev.ps1` workflow. It owns packaging, installation, backups, and hash verification.

## Confirm the Target and Environment

Record the branch, commit, and existing changes with `git status --short --branch` and `git log -1 --oneline`. Preserve the selected checkout. Uncommitted product changes are included in the build; disclose them.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ./dev.ps1 doctor
```

Use the resolved `Sts2Path`, `ModsPath`, and `GodotPath`. Let `dev.ps1` select dependencies; do not pin versions or paths in this skill. For missing dependencies, follow `README.md`.

Check `Get-Process -Name SlayTheSpire2 -ErrorAction SilentlyContinue`. Packaging may proceed while the game runs. If it is running, ask the user to close it and hold installation until it exits.

## Package or Install

For packaging only:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ./dev.ps1 publish -ExecutionContextLabel sandbox
```

For an authorized installation:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ./dev.ps1 deploy -ExecutionContextLabel sandbox
```

Use `-Configuration` only when requested. `publish` and `deploy` default to `Release` (3-file bundle: DLL, PCK, JSON manifest; PDB excluded and stale PDB purged from staging and destination); pass `-Configuration Debug` explicitly when a 4-file Debug bundle with PDB is requested for local stack traces. Set `-ExecutionContextLabel` to the actual invocation context: `sandbox`, `escalated`, or `local`. This label records the caller's knowledge; it does not grant or detect permissions. Omit it if unknown.

`publish` and `deploy` perform the five Python static gates, C# build, MegaDot resource import, PCK export, and Stage 2 PCK validation (`scripts/check_pck_package.py`, hard-failing on path/extension/orphan leaks or unexpected PDB in `Release` and writing `artifacts/runtime/packaging-.../pck-report.json`). Note that `dev.ps1 build` (including `.githooks/pre-commit`) and default `dev.ps1 card-tests` overwrite the shared `artifacts/mods/Sts2WD/` staging directory with Debug outputs; `deploy` always republishes fresh outputs before installing. Animation rig checks run only through `dev.ps1 anim`; [check scope](/tests/rig-checks.md) documents them.

`deploy` packages first, validates the PCK and expected bundle files (3 files on `Release`, 4 files on `-Configuration Debug`) and game process, backs up all existing installed files (including any prior PDB), purges stale PDB when installing `Release`, copies only the expected bundle files, and compares SHA256 hashes. Apply required sandbox permission to the command. An installation request authorizes replacing the mod files; do not ask for the same confirmation again. Avoid separate copy commands or a redundant build/publish before deploy.

Completion requires exit code 0, Stage 2 PCK check pass, and SHA256 hash matches for every expected bundle file (3 on `Release`, 4 on `Debug`). Preserve the printed backup path and `pck-report.json` path. A resource-export completion line or old output files do not establish success. After a partial installation failure, report the backup path and inspect installed state before recovery.

## Diagnose Failures Without Installing Failed Output

Each `publish`/`deploy` run writes full logs and per-step records to a unique `artifacts/runtime/packaging-...` directory (see [packaging output and logs](/docs/development-tools.md#패키징-출력과-로그)). When diagnosing a failure, read `run.json` and the failed step's JSON first, then inspect only a bounded excerpt around the relevant diagnostic in that step's log; never dump all logs together, credentials, or the process environment.

Rig checks retain their `*.stdout.log`, `*.stderr.log`, `*.engine.log`, and `*.exitcode` files in the same diagnostic directory. For process-result capture and MegaDot startup-log crashes, use [Build execution and diagnostics](/docs/agents/build-troubleshooting.md).

For `Failed to read the root certificate store` or explicit access denial, retry once through the tool's escalation mechanism and mark the new run `escalated`. Keep both runs for comparison.

If the retry fails, hold installation of that failed output and continue safe diagnosis within the authorized task. Compare the actual error between attempts, narrow the failing command, and follow evidence-based investigation (Han's `investigate` skill). A changed error needs a new hypothesis, not repeated blind retries. Leave system execution policy and certificate settings unchanged.

Once diagnosis or a fix produces a successful full workflow, continue the authorized installation. Ask for input only when a concrete missing decision or permission blocks further progress.

Check `git status --short` afterward. Remove generated `.cs.uid` files only if they were absent at task start and are confirmed to belong to this run. Preserve existing changes and tracked resources.

## Completion Report

Report branch/commit, destination, configuration, build/package result, Stage 2 PCK check and `pck-report.json` summary, expected bundle-file hash comparison (3 files on `Release` plus any purged stale PDB; 4 files on `-Configuration Debug`), backup and diagnostics paths. Distinguish operational recovery from a verified root-cause fix: successful reruns alone do not establish cause or permanent remediation.

State tests actually run and verification not performed. Building and matching hashes are not in-game verification. Launch the game or change mod settings only when requested. If activation was not checked, tell the user that BaseLib and Sts2WD must be enabled.
