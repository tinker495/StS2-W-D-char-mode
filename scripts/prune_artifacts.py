"""Inspect and enforce a disk-space budget on the repository's ignored artifacts directory."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import time
from typing import Iterable

GIB = 1024 ** 3
MIB = 1024 ** 2
ENV_MAX_GB = "STS2WD_ARTIFACTS_MAX_GB"
DEFAULT_MAX_GB = 5.0
DEFAULT_TARGET_RATIO = 0.7
DEFAULT_KEEP_BACKUPS = 2
DEFAULT_KEEP_PACKAGING = 3
DEFAULT_AUTO_MIN_AGE_SECONDS = 60

PROTECTED_TOP_NAMES = frozenset({".gdignore", "mods"})
PIN_MARKER = ".keep"
MANAGED_CONTAINER_NAME = "runtime"
PR_PREFIX = "pr-"
BACKUP_PREFIX = "local-install-backup-"
PACKAGING_PREFIX = "packaging-"

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARTIFACTS_DIR = REPO_ROOT / "artifacts"


@dataclass
class ArtifactEntry:
    path: Path
    rel_name: str
    is_dir: bool
    size_bytes: int
    file_count: int
    latest_mtime: float
    tier: int  # 0 = protected, 1 = ephemeral/runtime, 2 = pr-*
    protection_reason: str | None = None


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def default_max_gb_from_env() -> float:
    raw = os.environ.get(ENV_MAX_GB)
    if raw is None or not raw.strip():
        return DEFAULT_MAX_GB
    try:
        value = float(raw)
    except ValueError:
        return DEFAULT_MAX_GB
    return value if value > 0 else DEFAULT_MAX_GB


def is_reparse_or_symlink(path: Path, st: os.stat_result | None = None) -> bool:
    if path.is_symlink():
        return True
    if st is None:
        try:
            st = os.lstat(path)
        except OSError:
            return False
    attrs = getattr(st, "st_file_attributes", 0)
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(reparse_flag and (attrs & reparse_flag))


def measure_entry(path: Path) -> tuple[int, int, float]:
    """Return (size_bytes, file_count, latest_mtime) without following symlinks/junctions."""
    try:
        root_stat = os.lstat(path)
    except OSError:
        return 0, 0, 0.0

    latest_mtime = root_stat.st_mtime
    if is_reparse_or_symlink(path, root_stat):
        return 0, 1, latest_mtime
    if not stat.S_ISDIR(root_stat.st_mode):
        return root_stat.st_size, 1, latest_mtime

    total_bytes = 0
    file_count = 0
    stack: list[str] = [str(path)]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as iterator:
                for entry in iterator:
                    try:
                        st = entry.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if st.st_mtime > latest_mtime:
                        latest_mtime = st.st_mtime
                    if entry.is_symlink():
                        file_count += 1
                        continue
                    attrs = getattr(st, "st_file_attributes", 0)
                    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
                    if reparse_flag and (attrs & reparse_flag):
                        file_count += 1
                        continue
                    if stat.S_ISDIR(st.st_mode):
                        stack.append(entry.path)
                    else:
                        total_bytes += st.st_size
                        file_count += 1
        except OSError:
            continue
    return total_bytes, file_count, latest_mtime


def resolve_protected_paths(raw_paths: Iterable[str], artifacts_dir: Path) -> list[Path]:
    resolved_root = artifacts_dir.resolve(strict=False)
    protected: list[Path] = []
    for raw in raw_paths:
        if not raw or not raw.strip():
            continue
        candidate = Path(raw)
        if not candidate.is_absolute():
            candidate = REPO_ROOT / candidate
        resolved = candidate.resolve(strict=False)
        if resolved == resolved_root or is_strictly_inside(resolved, resolved_root):
            protected.append(resolved)
    return protected


def is_strictly_inside(candidate: Path, root: Path) -> bool:
    try:
        candidate.relative_to(root)
    except ValueError:
        return False
    return candidate != root


def is_protected_path(candidate: Path, protected_paths: list[Path]) -> bool:
    resolved = candidate.resolve(strict=False)
    for protected in protected_paths:
        if resolved == protected:
            return True
        if is_strictly_inside(protected, resolved) or is_strictly_inside(resolved, protected):
            return True
    return False


def has_pin_marker(path: Path) -> bool:
    return path.is_dir() and not is_reparse_or_symlink(path) and (path / PIN_MARKER).exists()


def to_windows_long_path(path: Path) -> str:
    text = os.path.abspath(str(path))
    if os.name != "nt" or text.startswith("\\\\?\\"):
        return text
    if text.startswith("\\\\"):
        return "\\\\?\\UNC\\" + text[2:]
    return "\\\\?\\" + text


def _handle_readonly_remove(func, target_path, _exc) -> None:
    os.chmod(target_path, stat.S_IWRITE)
    func(target_path)


def remove_path(path: Path, artifacts_dir: Path) -> tuple[bool, str | None]:
    resolved_root = artifacts_dir.resolve(strict=False)
    resolved_target = path.resolve(strict=False)
    if not is_strictly_inside(resolved_target, resolved_root):
        return False, f"Refusing to delete path outside artifacts root: {path}"

    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return True, None
    except OSError as exc:
        return False, str(exc)

    try:
        if is_reparse_or_symlink(path, st):
            if stat.S_ISDIR(st.st_mode):
                os.rmdir(path)
            else:
                os.unlink(path)
            return True, None
        if not stat.S_ISDIR(st.st_mode):
            try:
                os.unlink(path)
            except PermissionError:
                os.chmod(path, stat.S_IWRITE)
                os.unlink(path)
            return True, None

        target_str = to_windows_long_path(path)
        if sys.version_info >= (3, 12):
            shutil.rmtree(target_str, onexc=_handle_readonly_remove)
        else:
            shutil.rmtree(target_str, onerror=_handle_readonly_remove)
        return True, None
    except OSError as exc:
        return False, str(exc)


def scan_artifacts(
    artifacts_dir: Path,
    protected_paths: list[Path],
    min_age_seconds: int,
    keep_backups: int,
    keep_packaging: int,
    now: float,
) -> list[ArtifactEntry]:
    entries: list[ArtifactEntry] = []
    try:
        top_items = list(os.scandir(artifacts_dir))
    except OSError:
        return entries

    for item in top_items:
        item_path = Path(item.path)
        name = item.name
        is_dir = item.is_dir(follow_symlinks=False)

        if name == MANAGED_CONTAINER_NAME and is_dir and not is_reparse_or_symlink(item_path):
            entries.extend(
                scan_runtime_container(
                    item_path,
                    protected_paths=protected_paths,
                    min_age_seconds=min_age_seconds,
                    keep_backups=keep_backups,
                    keep_packaging=keep_packaging,
                    now=now,
                )
            )
            continue

        size_bytes, file_count, latest_mtime = measure_entry(item_path)
        reason = classify_protection(
            item_path,
            top_name=name,
            latest_mtime=latest_mtime,
            protected_paths=protected_paths,
            min_age_seconds=min_age_seconds,
            now=now,
        )
        if reason is not None:
            tier = 0
        elif is_dir and name.startswith(PR_PREFIX):
            tier = 2
        else:
            tier = 1
        entries.append(
            ArtifactEntry(
                path=item_path,
                rel_name=name,
                is_dir=is_dir,
                size_bytes=size_bytes,
                file_count=file_count,
                latest_mtime=latest_mtime,
                tier=tier,
                protection_reason=reason,
            )
        )
    return entries


def scan_runtime_container(
    runtime_dir: Path,
    protected_paths: list[Path],
    min_age_seconds: int,
    keep_backups: int,
    keep_packaging: int,
    now: float,
) -> list[ArtifactEntry]:
    children: list[ArtifactEntry] = []
    try:
        raw_children = list(os.scandir(runtime_dir))
    except OSError:
        return children

    for child in raw_children:
        child_path = Path(child.path)
        is_dir = child.is_dir(follow_symlinks=False)
        size_bytes, file_count, latest_mtime = measure_entry(child_path)
        reason: str | None = None
        if has_pin_marker(child_path):
            reason = "pinned"
        elif is_protected_path(child_path, protected_paths):
            reason = "protected"
        elif min_age_seconds > 0 and (now - latest_mtime) < min_age_seconds:
            reason = "active-grace"
        children.append(
            ArtifactEntry(
                path=child_path,
                rel_name=f"{MANAGED_CONTAINER_NAME}/{child.name}",
                is_dir=is_dir,
                size_bytes=size_bytes,
                file_count=file_count,
                latest_mtime=latest_mtime,
                tier=0 if reason is not None else 1,
                protection_reason=reason,
            )
        )

    backups = sorted(
        (c for c in children if c.path.name.startswith(BACKUP_PREFIX)),
        key=lambda c: c.latest_mtime,
        reverse=True,
    )
    for entry in backups[:keep_backups]:
        if entry.protection_reason is None:
            entry.tier = 0
            entry.protection_reason = "recent-backup"

    packaging = sorted(
        (c for c in children if c.path.name.startswith(PACKAGING_PREFIX)),
        key=lambda c: c.latest_mtime,
        reverse=True,
    )
    for entry in packaging[:keep_packaging]:
        if entry.protection_reason is None:
            entry.tier = 0
            entry.protection_reason = "recent-packaging"

    return children


def classify_protection(
    path: Path,
    top_name: str,
    latest_mtime: float,
    protected_paths: list[Path],
    min_age_seconds: int,
    now: float,
) -> str | None:
    if top_name in PROTECTED_TOP_NAMES:
        return "infrastructure"
    if has_pin_marker(path):
        return "pinned"
    if is_protected_path(path, protected_paths):
        return "protected"
    if min_age_seconds > 0 and (now - latest_mtime) < min_age_seconds:
        return "active-grace"
    return None


def scan_pr_children(
    pr_entry: ArtifactEntry,
    protected_paths: list[Path],
    min_age_seconds: int,
    now: float,
) -> list[ArtifactEntry]:
    children: list[ArtifactEntry] = []
    try:
        raw_children = list(os.scandir(pr_entry.path))
    except OSError:
        return children

    for child in raw_children:
        child_path = Path(child.path)
        is_dir = child.is_dir(follow_symlinks=False)
        size_bytes, file_count, latest_mtime = measure_entry(child_path)
        reason: str | None = None
        if has_pin_marker(child_path):
            reason = "pinned"
        elif is_protected_path(child_path, protected_paths):
            reason = "protected"
        elif min_age_seconds > 0 and (now - latest_mtime) < min_age_seconds:
            reason = "active-grace"
        children.append(
            ArtifactEntry(
                path=child_path,
                rel_name=f"{pr_entry.rel_name}/{child.name}",
                is_dir=is_dir,
                size_bytes=size_bytes,
                file_count=file_count,
                latest_mtime=latest_mtime,
                tier=0 if reason is not None else 2,
                protection_reason=reason,
            )
        )
    return children


def format_size(num_bytes: int) -> str:
    if num_bytes >= GIB:
        return f"{num_bytes / GIB:.2f} GiB"
    return f"{num_bytes / MIB:.2f} MiB"


def eviction_sort_key(entry: ArtifactEntry) -> tuple[float, int, str]:
    return (entry.latest_mtime, -entry.size_bytes, entry.rel_name)


def prune_artifacts(
    artifacts_dir: Path,
    max_gb: float,
    target_gb: float,
    protected_paths: list[Path],
    min_age_seconds: int,
    keep_backups: int,
    keep_packaging: int,
    dry_run: bool,
    force: bool,
) -> dict:
    now = time.time()
    max_bytes = int(max_gb * GIB)
    target_bytes = int(target_gb * GIB)

    entries = scan_artifacts(
        artifacts_dir=artifacts_dir,
        protected_paths=protected_paths,
        min_age_seconds=min_age_seconds,
        keep_backups=keep_backups,
        keep_packaging=keep_packaging,
        now=now,
    )
    initial_bytes = sum(e.size_bytes for e in entries)
    protected_bytes = sum(e.size_bytes for e in entries if e.tier == 0)
    pruneable_bytes = initial_bytes - protected_bytes

    triggered = (initial_bytes >= max_bytes) or (force and initial_bytes > target_bytes)
    remaining_bytes = initial_bytes
    removed: list[dict] = []
    warnings: list[str] = []

    def try_evict(entry: ArtifactEntry) -> bool:
        nonlocal remaining_bytes
        if dry_run:
            remaining_bytes = max(0, remaining_bytes - entry.size_bytes)
            removed.append({"path": entry.rel_name, "bytes": entry.size_bytes, "dry_run": True})
            return True
        ok, err = remove_path(entry.path, artifacts_dir)
        if ok:
            remaining_bytes = max(0, remaining_bytes - entry.size_bytes)
            removed.append({"path": entry.rel_name, "bytes": entry.size_bytes, "dry_run": False})
            return True
        warnings.append(f"Skipped locked/unremovable entry {entry.rel_name}: {err}")
        return False

    if triggered and remaining_bytes > target_bytes:
        # Pass 1: Tier 1 ephemeral runs, logs, renders, old backups/packaging, ad-hoc experiments.
        tier1 = sorted((e for e in entries if e.tier == 1), key=eviction_sort_key)
        for entry in tier1:
            if remaining_bytes <= target_bytes:
                break
            try_evict(entry)

        # Pass 2a: Older Tier 2 pr-* directories (leave the single newest pr-* for Pass 2b/2c).
        tier2 = sorted((e for e in entries if e.tier == 2), key=eviction_sort_key)
        older_pr = tier2[:-1] if len(tier2) > 1 else []
        newest_pr = tier2[-1] if tier2 else None

        for entry in older_pr:
            if remaining_bytes <= target_bytes:
                break
            try_evict(entry)

        # Pass 2b: Intra-pr-* child pruning on the newest pr-* before considering whole-dir removal.
        if remaining_bytes > target_bytes and newest_pr is not None and newest_pr.is_dir:
            pr_children = scan_pr_children(
                newest_pr,
                protected_paths=protected_paths,
                min_age_seconds=min_age_seconds,
                now=now,
            )
            eligible_children = sorted((c for c in pr_children if c.tier != 0), key=eviction_sort_key)
            if len(eligible_children) > 1:
                for child in eligible_children[:-1]:
                    if remaining_bytes <= target_bytes:
                        break
                    if try_evict(child):
                        newest_pr.size_bytes = max(0, newest_pr.size_bytes - child.size_bytes)

        # Pass 2c: Evict the remaining newest pr-* itself if still above target_bytes.
        if remaining_bytes > target_bytes and newest_pr is not None:
            try_evict(newest_pr)

    if remaining_bytes >= max_bytes:
        warnings.append(
            f"artifacts remains at {format_size(remaining_bytes)} (cap {format_size(max_bytes)}); "
            f"protected/pinned entries account for {format_size(protected_bytes)}."
        )

    return {
        "artifacts_dir": str(artifacts_dir),
        "max_bytes": max_bytes,
        "target_bytes": target_bytes,
        "initial_bytes": initial_bytes,
        "remaining_bytes": remaining_bytes,
        "freed_bytes": initial_bytes - remaining_bytes,
        "protected_bytes": protected_bytes,
        "pruneable_bytes": pruneable_bytes,
        "triggered": triggered,
        "dry_run": dry_run,
        "removed_count": len(removed),
        "removed": removed,
        "warnings": warnings,
        "entries": entries,
    }


def print_status(report: dict) -> None:
    initial = report["initial_bytes"]
    cap = report["max_bytes"]
    status = "OVER CAP" if initial >= cap else "OK"
    print(
        f"artifacts status: {status} | total={format_size(initial)} "
        f"(cap={format_size(cap)}, target={format_size(report['target_bytes'])})"
    )
    print(
        f"  protected/pinned: {format_size(report['protected_bytes'])} | "
        f"pruneable: {format_size(report['pruneable_bytes'])}"
    )
    entries: list[ArtifactEntry] = report["entries"]
    top = sorted(entries, key=lambda e: e.size_bytes, reverse=True)[:15]
    if top:
        print("  top entries:")
        for entry in top:
            tag = f"protected:{entry.protection_reason}" if entry.tier == 0 else f"tier{entry.tier}"
            print(f"    {format_size(entry.size_bytes):>10s}  [{tag:26s}]  {entry.rel_name}")


def print_prune_summary(report: dict, auto_mode: bool) -> None:
    if auto_mode and not report["removed"] and not report["warnings"]:
        return

    verb = "Would prune" if report["dry_run"] else "Pruned"
    if report["removed"]:
        print(
            f"[artifacts-prune] {verb} {report['removed_count']} item(s), "
            f"freed {format_size(report['freed_bytes'])} "
            f"({format_size(report['initial_bytes'])} -> {format_size(report['remaining_bytes'])}, "
            f"cap {format_size(report['max_bytes'])})."
        )
        if not auto_mode:
            for item in report["removed"][:20]:
                print(f"  - {format_size(item['bytes']):>10s}  {item['path']}")
            if len(report["removed"]) > 20:
                print(f"  ... and {len(report['removed']) - 20} more item(s)")
    elif not auto_mode:
        print(
            f"[artifacts-prune] Nothing to prune: total={format_size(report['initial_bytes'])} "
            f"(cap={format_size(report['max_bytes'])}, target={format_size(report['target_bytes'])})."
        )

    for warning in report["warnings"]:
        print(f"[artifacts-prune] WARNING: {warning}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=DEFAULT_ARTIFACTS_DIR,
        help="Target artifacts directory (default: <repo>/artifacts).",
    )
    parser.add_argument(
        "--max-gb",
        type=float,
        default=default_max_gb_from_env(),
        help=f"Cap in GiB that triggers pruning (default: ${ENV_MAX_GB} or {DEFAULT_MAX_GB}).",
    )
    parser.add_argument(
        "--target-gb",
        type=float,
        default=None,
        help="Target GiB watermark after pruning (default: 70%% of --max-gb).",
    )
    parser.add_argument(
        "--protect",
        action="append",
        default=[],
        help="Path inside the artifacts directory to protect during this run (repeatable).",
    )
    parser.add_argument(
        "--min-age-seconds",
        type=int,
        default=None,
        help="Protect entries modified within this many seconds (default: 60 with --auto, else 0).",
    )
    parser.add_argument(
        "--keep-backups",
        type=int,
        default=DEFAULT_KEEP_BACKUPS,
        help=f"Newest runtime/local-install-backup-* directories to retain (default: {DEFAULT_KEEP_BACKUPS}).",
    )
    parser.add_argument(
        "--keep-packaging",
        type=int,
        default=DEFAULT_KEEP_PACKAGING,
        help=f"Newest runtime/packaging-* directories to retain (default: {DEFAULT_KEEP_PACKAGING}).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report what would be pruned without deleting.")
    parser.add_argument("--status", action="store_true", help="Show current artifacts size breakdown and exit.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Prune down to --target-gb even if current size is below --max-gb.",
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Quiet hook mode: print nothing when under cap and protect recently modified runs.",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_gb <= 0:
        parser.error("--max-gb must be > 0")
    target_gb = (
        min(args.max_gb, round(args.max_gb * DEFAULT_TARGET_RATIO, 3))
        if args.target_gb is None
        else args.target_gb
    )
    if target_gb < 0 or target_gb > args.max_gb:
        parser.error("--target-gb must be between 0 and --max-gb")
    min_age_seconds = (
        DEFAULT_AUTO_MIN_AGE_SECONDS if (args.min_age_seconds is None and args.auto) else (args.min_age_seconds or 0)
    )
    if min_age_seconds < 0:
        parser.error("--min-age-seconds must be >= 0")
    if args.keep_backups < 0 or args.keep_packaging < 0:
        parser.error("--keep-backups and --keep-packaging must be >= 0")

    artifacts_dir = args.artifacts_dir.resolve(strict=False)
    if not artifacts_dir.is_dir():
        if args.json:
            print(json.dumps({"artifacts_dir": str(artifacts_dir), "initial_bytes": 0, "remaining_bytes": 0, "removed_count": 0}))
        elif not args.auto:
            print(f"artifacts directory does not exist yet: {artifacts_dir}")
        return 0

    protected_paths = resolve_protected_paths(args.protect, artifacts_dir)
    report = prune_artifacts(
        artifacts_dir=artifacts_dir,
        max_gb=args.max_gb,
        target_gb=target_gb,
        protected_paths=protected_paths,
        min_age_seconds=min_age_seconds,
        keep_backups=args.keep_backups,
        keep_packaging=args.keep_packaging,
        dry_run=args.dry_run or args.status,
        force=args.force and not args.status,
    )

    if args.json:
        serializable = {k: v for k, v in report.items() if k != "entries"}
        print(json.dumps(serializable, ensure_ascii=False, indent=2))
        return 0

    if args.status:
        print_status(report)
    else:
        print_prune_summary(report, auto_mode=args.auto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
