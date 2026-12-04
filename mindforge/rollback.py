"""Shared binary rollback mechanism for MindForge."""

import hashlib
import os
import stat
from pathlib import Path
from tempfile import NamedTemporaryFile


def restore_original(
    target: Path,
    original_source: bytes,
    repository_root: Path,
    authorized_target: str,
    original_hash: str,
) -> bool:
    """Restore an authorized file and verify its binary integrity."""

    root = repository_root.resolve(strict=True)
    expected = root / authorized_target

    if target.is_symlink() or expected.is_symlink():
        raise ValueError("Symbolic links are not authorized.")

    target = target.resolve(strict=True)
    expected = expected.resolve(strict=True)

    if not target.is_relative_to(root):
        raise ValueError("Target is outside the authorized repository.")

    if target != expected:
        raise ValueError("Unauthorized rollback target.")

    if not target.is_file():
        raise ValueError("Rollback target is not a regular file.")

    if hashlib.sha256(original_source).hexdigest() != original_hash:
        raise ValueError("Original source integrity check failed.")

    if target.read_bytes() == original_source:
        return True

    temporary_path = None
    original_mode = stat.S_IMODE(target.stat().st_mode)

    try:
        with NamedTemporaryFile(
            mode="wb",
            dir=target.parent,
            prefix=".mindforge-rollback-",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(original_source)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.chmod(temporary_path, original_mode)

        os.replace(temporary_path, target)

        restored_hash = hashlib.sha256(
            target.read_bytes()
        ).hexdigest()

        return restored_hash == original_hash

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)