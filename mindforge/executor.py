"""Controlled execution of approved engineering operations."""

import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter


@dataclass(frozen=True)
class ApprovedOperation:
    command: tuple[str, ...]
    working_directory: Path
    timeout_seconds: int = 30


class ControlledExecutor:
    """Execute only explicitly registered operations."""

    def __init__(
        self,
        allowed_root: Path,
        operations: dict[str, ApprovedOperation],
    ):
        self.allowed_root = Path(allowed_root).resolve(strict=True)
        self.operations = dict(operations)
        self.audit_log = []

        if not self.allowed_root.is_dir():
            raise ValueError("Invalid execution root.")

        for operation in self.operations.values():
            self._validate_operation(operation)

    def _validate_operation(
        self,
        operation: ApprovedOperation,
    ) -> Path:
        directory = Path(
            operation.working_directory
        ).resolve(strict=True)

        if not directory.is_dir():
            raise ValueError("Invalid working directory.")

        if not directory.is_relative_to(self.allowed_root):
            raise ValueError("Working directory outside allowed root.")

        if not operation.command:
            raise ValueError("Empty command.")

        if not all(
            isinstance(argument, str) and argument
            for argument in operation.command
        ):
            raise ValueError("Invalid command arguments.")

        executable = Path(operation.command[0])

        if not executable.is_absolute():
            raise ValueError("Executable must use an absolute path.")

        if not executable.is_file():
            raise ValueError("Executable not found.")

        if os.name == "nt" and executable.suffix.lower() != ".exe":
            raise ValueError("Unsupported executable type.")

        if not 0 < operation.timeout_seconds <= 120:
            raise ValueError("Invalid execution timeout.")

        return directory

    def _build_environment(self) -> dict[str, str]:
        """Pass only essential environment variables."""

        environment = {
            "PYTHONIOENCODING": "utf-8",
            "PYTHONNOUSERSITE": "1",
        }

        if os.name == "nt":
            system_root = os.environ.get("SYSTEMROOT")

            if not system_root:
                raise ValueError("SYSTEMROOT is not configured.")

            environment["SYSTEMROOT"] = system_root

        return environment

    def _record(self, result: dict) -> dict:
        self.audit_log.append(dict(result))
        return result

    def execute(
        self,
        operation_id: str,
        human_approved: bool = False,
    ) -> dict:
        """Execute an approved operation and capture evidence."""

        result = {
            "operation_id": operation_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "human_approved": human_approved is True,
        }

        if operation_id not in self.operations:
            return self._record({
                **result,
                "status": "blocked",
                "reason": "Operation is not authorized.",
            })

        if human_approved is not True:
            return self._record({
                **result,
                "status": "blocked",
                "reason": "Human approval is required.",
            })

        operation = self.operations[operation_id]

        try:
            directory = self._validate_operation(operation)
            environment = self._build_environment()

        except (ValueError, OSError) as error:
            return self._record({
                **result,
                "status": "blocked",
                "reason": str(error),
            })

        started = perf_counter()

        try:
            completed = subprocess.run(
                operation.command,
                cwd=directory,
                shell=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=operation.timeout_seconds,
                stdin=subprocess.DEVNULL,
                env=environment,
            )

            return self._record({
                **result,
                "status": "completed",
                "exit_code": completed.returncode,
                "stdout": completed.stdout,
                "stderr": completed.stderr,
                "duration_seconds": round(
                    perf_counter() - started, 3
                ),
            })

        except subprocess.TimeoutExpired:
            return self._record({
                **result,
                "status": "timeout",
                "duration_seconds": round(
                    perf_counter() - started, 3
                ),
            })

        except OSError as error:
            return self._record({
                **result,
                "status": "execution_error",
                "reason": str(error),
                "duration_seconds": round(
                    perf_counter() - started, 3
                ),
            })