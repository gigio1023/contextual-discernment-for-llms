#!/usr/bin/env python
"""Package a no-weight micro-study run directory for transfer or review."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PATH_KEYS = {
    "config_file",
    "cuda_smoke_report_file",
    "eval_file",
    "report_file",
    "runtime_check_file",
    "runtime_report_file",
    "taxonomy_file",
}


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_path(repo_root: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else repo_root / path


def archive_name(path: Path, repo_root: Path, run_dir: Path) -> str:
    try:
        return path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        pass
    try:
        return f"{run_dir.name}/{path.resolve().relative_to(run_dir.resolve()).as_posix()}"
    except ValueError:
        digest = hashlib.sha256(str(path.resolve()).encode("utf-8")).hexdigest()[:12]
        return f"external/{digest}-{path.name}"


def collect_manifest_paths(value: Any, repo_root: Path) -> set[Path]:
    paths: set[Path] = set()

    def walk(node: Any, key: str | None = None) -> None:
        if isinstance(node, dict):
            for child_key, child_value in node.items():
                if child_key in {"artifacts", "expected_outputs"} and isinstance(child_value, dict):
                    for artifact_value in child_value.values():
                        if isinstance(artifact_value, str) and artifact_value:
                            paths.add(resolve_path(repo_root, artifact_value))
                    continue
                walk(child_value, child_key)
            return
        if isinstance(node, list):
            for child in node:
                walk(child, key)
            return
        if key in PATH_KEYS and isinstance(node, str) and node:
            paths.add(resolve_path(repo_root, node))

    walk(value)
    return paths


def collect_files(run_dir: Path, repo_root: Path, output_file: Path) -> tuple[list[Path], list[str]]:
    files: set[Path] = set()
    missing: list[str] = []
    output_resolved = output_file.resolve()

    for path in run_dir.rglob("*"):
        if path.is_file() and path.resolve() != output_resolved:
            files.add(path)

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = read_json(manifest_path)
        for referenced_path in collect_manifest_paths(manifest, repo_root):
            if referenced_path.exists() and referenced_path.is_file() and referenced_path.resolve() != output_resolved:
                files.add(referenced_path)
            else:
                missing.append(str(referenced_path))

    return sorted(files, key=lambda path: archive_name(path, repo_root, run_dir)), sorted(set(missing))


def evidence_status(run_dir: Path, require_ready: bool) -> str | None:
    evidence_path = run_dir / "evidence-package.json"
    if not evidence_path.exists():
        if require_ready:
            raise ValueError(f"{evidence_path}: missing evidence package; run finalize_micro_study_package.py first")
        return None
    evidence = read_json(evidence_path)
    status = evidence.get("status")
    if not isinstance(status, str):
        raise ValueError(f"{evidence_path}: status must be a string")
    if require_ready and status != "ready":
        raise ValueError(f"{evidence_path}: status is {status!r}, expected 'ready'")
    return status


def write_bundle(
    *,
    run_dir: Path,
    output_file: Path,
    repo_root: Path,
    require_ready: bool,
    overwrite: bool,
) -> dict[str, Any]:
    if not run_dir.exists() or not run_dir.is_dir():
        raise ValueError(f"{run_dir}: run directory does not exist")
    if output_file.exists() and not overwrite:
        raise ValueError(f"{output_file}: file exists; pass --overwrite to replace it")

    status = evidence_status(run_dir, require_ready)
    files, missing = collect_files(run_dir, repo_root, output_file)
    if not files:
        raise ValueError(f"{run_dir}: no files found to package")
    if require_ready and missing:
        raise ValueError("ready bundle has missing manifest-referenced files: " + ", ".join(missing))

    output_file.parent.mkdir(parents=True, exist_ok=True)
    manifest_files: list[dict[str, Any]] = []
    with zipfile.ZipFile(output_file, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in files:
            arcname = archive_name(path, repo_root, run_dir)
            bundle.write(path, arcname)
            manifest_files.append(
                {
                    "archive_name": arcname,
                    "path": str(path),
                    "bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
            )

        bundle_manifest = {
            "schema_version": "micro_study_evidence_bundle_v0",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "run_dir": str(run_dir),
            "bundle_file": str(output_file),
            "require_ready": require_ready,
            "evidence_package_status": status,
            "missing_referenced_files": missing,
            "file_count": len(manifest_files),
            "files": manifest_files,
        }
        bundle.writestr(
            "bundle-manifest.json",
            json.dumps(bundle_manifest, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        )

    return {
        "schema_version": "micro_study_evidence_bundle_report_v0",
        "status": "written",
        "run_dir": str(run_dir),
        "bundle_file": str(output_file),
        "require_ready": require_ready,
        "evidence_package_status": status,
        "missing_referenced_files": missing,
        "file_count": len(manifest_files),
        "bundle_sha256": sha256_file(output_file),
        "bundle_bytes": output_file.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--output-file", type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--require-ready", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    run_dir = args.run_dir
    output_file = args.output_file or run_dir / f"{run_dir.name}-evidence-bundle.zip"

    try:
        report = write_bundle(
            run_dir=run_dir,
            output_file=output_file,
            repo_root=args.repo_root,
            require_ready=args.require_ready,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
