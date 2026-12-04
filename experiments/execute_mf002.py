"""Execute the integrated MindForge AI cycle for MF-002."""

import ast
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess

from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

from mindforge.core import run_cycle
from mindforge.executor import ApprovedOperation, ControlledExecutor
from mindforge.rollback import restore_original

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RESEARCH_ROOT = Path(
    os.environ.get(
        "MINDFORGE_RESEARCH_ROOT",
        str(PROJECT_ROOT.parent / "mindforge-research"),
    )
).expanduser().resolve()

CANDIDATE = RESEARCH_ROOT / "black-candidate-002"
TEST_SCRIPT = PROJECT_ROOT / "experiments" / "verify_mf002.py"
TARGET_FILE = "src/black/comments.py"
BASE_COMMIT = "300d1d8f82a463f5e67971df5950f7643b22b8a3"
CASE_ID = "MF-002"
DESCRIPTION = (
    "Black raises InvalidInput when formatting a one-line with statement "
    "containing a fmt: skip directive in preview mode. "
    'Input: with open("file.txt") as f:    content = f.read() # fmt: skip\\n. '
    "Configuration: black.Mode(preview=True). "
    "Expected behavior: preserve the original source exactly and ensure "
    "formatting is idempotent."
)
ERROR_MESSAGE = "InvalidInput: Cannot parse: 1:4: with."


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def classify_result(result):
    if result["status"] != "completed":
        return "not_run"

    exit_code = result["exit_code"]
    stdout = result["stdout"]

    if result["operation_id"] == "regression":
        if (
            exit_code == 0
            and re.search(r"\b197 passed\b", stdout)
        ):
            return "passed"

        if (
            exit_code == 1
            and re.search(r"\b\d+ failed\b", stdout)
        ):
            return "failed"

        return "not_run"

    if (
        exit_code == 0
        and "PASS: Protected source preserved." in stdout
        and "PASS: Formatting is idempotent." in stdout
    ):
        return "passed"

    if (
        exit_code == 1
        and "FAIL: Black raised InvalidInput:" in stdout
    ):
        return "failed"

    if (
        result["operation_id"] == "after"
        and exit_code == 1
        and (
            "FAIL: Protected source was modified." in stdout
            or "FAIL: Formatting is not idempotent." in stdout
        )
    ):
        return "failed"

    return "not_run"


def generate_patch(proposal, original_source, start, end):
    """Generate a deterministic patch from an authorized source block."""

    if not isinstance(proposal, dict):
        raise ValueError("Invalid source proposal.")

    if proposal.get("target_file") != TARGET_FILE:
        raise ValueError("Unauthorized target file.")

    original_code = proposal.get("original_code")
    replacement_code = proposal.get("replacement_code")

    if not isinstance(original_code, str) or not original_code.strip():
        raise ValueError("Empty original source block.")

    if not isinstance(replacement_code, str) or not replacement_code.strip():
        raise ValueError("Empty replacement source block.")

    if original_code == replacement_code:
        raise ValueError("Proposal contains no source changes.")

    if len(replacement_code.encode("utf-8")) > 32768:
        raise ValueError("Replacement exceeds size limit.")

    original_text = original_source.decode("utf-8")

    if not original_text.endswith("\n"):
        raise ValueError("Source must end with a newline.")

    if "\r\n" in original_text:
        newline = "\r\n"

        remaining = original_text.replace("\r\n", "")

        if "\r" in remaining or "\n" in remaining:
            raise ValueError("Mixed source newline formats.")

    else:
        newline = "\n"

        if "\r" in original_text:
            raise ValueError("Unsupported source newline format.")

    if "\r" in original_code or "\r" in replacement_code:
        raise ValueError("Invalid proposal newline format.")

    original_lines = original_text.splitlines(keepends=True)

    old_block = (
        original_code.removesuffix("\n") + "\n"
    ).replace("\n", newline)

    new_block = (
        replacement_code.removesuffix("\n") + "\n"
    ).replace("\n", newline)

    old_lines = old_block.splitlines(keepends=True)
    new_lines = new_block.splitlines(keepends=True)

    matches = [
        index
        for index in range(len(original_lines) - len(old_lines) + 1)
        if original_lines[index:index + len(old_lines)] == old_lines
    ]

    if len(matches) != 1:
        raise ValueError(
            "Original source block must match exactly once. "
            f"Matches found: {len(matches)}."
        )

    index = matches[0]

    if index < start - 1 or index + len(old_lines) > end:
        raise ValueError("Correction exceeds authorized source excerpt.")

    corrected_lines = (
        original_lines[:index]
        + new_lines
        + original_lines[index + len(old_lines):]
    )

    corrected_text = "".join(corrected_lines)

    if corrected_text == original_text:
        raise ValueError("Proposal contains no effective changes.")

    try:
        ast.parse(corrected_text)

    except SyntaxError as error:
        raise ValueError(
            f"Invalid corrected Python syntax: {error}"
        ) from error

    diff = difflib.unified_diff(
        original_lines,
        corrected_lines,
        fromfile=f"a/{TARGET_FILE}",
        tofile=f"b/{TARGET_FILE}",
        n=3,
        lineterm="\n",
    )

    patch = (
        f"diff --git a/{TARGET_FILE} b/{TARGET_FILE}\n"
        + "".join(diff)
    )

    validate_patch_scope(patch)

    return patch


def validate_patch_scope(patch):
    """Accept only a textual patch for the authorized file."""

    if not isinstance(patch, str) or not patch.strip():
        raise ValueError("Empty correction patch.")

    if len(patch.encode("utf-8")) > 32768:
        raise ValueError("Correction patch exceeds size limit.")

    lines = patch.splitlines()

    expected_header = (
        f"diff --git a/{TARGET_FILE} b/{TARGET_FILE}"
    )

    if (
        not lines
        or lines[0] != expected_header
        or lines.count(expected_header) != 1
    ):
        raise ValueError("Invalid patch target.")

    if sum(
        line.startswith("diff --git ")
        for line in lines
    ) != 1:
        raise ValueError("Multiple file changes are forbidden.")

    old_headers = [
        line for line in lines
        if line.startswith("--- ")
    ]

    new_headers = [
        line for line in lines
        if line.startswith("+++ ")
    ]

    if old_headers != [f"--- a/{TARGET_FILE}"]:
        raise ValueError("Unauthorized original file.")

    if new_headers != [f"+++ b/{TARGET_FILE}"]:
        raise ValueError("Unauthorized destination file.")

    forbidden = (
        "new file mode ",
        "deleted file mode ",
        "old mode ",
        "new mode ",
        "rename from ",
        "rename to ",
        "copy from ",
        "copy to ",
        "GIT binary patch",
        "Binary files ",
    )

    if any(
        line.startswith(forbidden)
        for line in lines
    ):
        raise ValueError("Forbidden patch operation.")

    if not any(
        line.startswith("@@ ")
        for line in lines
    ):
        raise ValueError("Patch contains no valid hunk.")

    if not any(
        line.startswith(("+", "-"))
        and not line.startswith(("+++ ", "--- "))
        for line in lines
    ):
        raise ValueError("Patch contains no source changes.")


def main():

    git = shutil.which("git")

    if not git:
        raise RuntimeError("Git executable not found.")

    git = str(Path(git).resolve())

    if not os.environ.get("SIE_API_KEY"):
        raise RuntimeError("SIE_API_KEY is not configured.")

    evidence_dir = (
        RESEARCH_ROOT / "evidence" / "executions"
    )

    evidence_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(
        timezone.utc
    ).isoformat().replace(":", "-")

    evidence_path = (
        evidence_dir
        / f"{CASE_ID}_integrated_{timestamp}.json"
    )

    target = CANDIDATE / TARGET_FILE

    python = (
        CANDIDATE / ".venv" / "Scripts" / "python.exe"
    )

    git_audit = []

    def git_command(*arguments):

        environment = {
            key: value
            for key, value in os.environ.items()
            if key.upper() in {
                "SYSTEMROOT",
                "PATH",
                "TEMP",
                "TMP",
            }
        }

        environment["GIT_TERMINAL_PROMPT"] = "0"
        environment["GIT_CONFIG_NOSYSTEM"] = "1"
        environment["GIT_CONFIG_GLOBAL"] = os.devnull

        result = subprocess.run(
            [
                git,
                "-c",
                "core.hooksPath=" + os.devnull,
                "-C",
                str(CANDIDATE),
                *arguments,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            shell=False,
            stdin=subprocess.DEVNULL,
            env=environment,
        )

        git_audit.append({
            "arguments": list(arguments),
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
        })

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr or result.stdout
                or "Git operation failed."
            )

        return result.stdout

    def repository_status():
        return git_command(
            "status",
            "--porcelain",
            "--untracked-files=all",
        ).strip()

    if repository_status():
        raise RuntimeError(
            "Candidate repository is not clean."
        )

    current_commit = git_command(
        "rev-parse", "HEAD"
    ).strip()

    if current_commit != BASE_COMMIT:
        raise RuntimeError(
            "Incorrect MF-002 baseline commit. "
            f"Current: {current_commit}. Required: {BASE_COMMIT}. "
            "Execution blocked."
        )

    if repository_status():
        raise RuntimeError(
            "Candidate repository is not clean."
        )

    if git_command(
        "rev-parse", "HEAD"
    ).strip() != BASE_COMMIT:
        raise RuntimeError("Incorrect baseline commit.")

    if (
        target.is_symlink()
        or not target.is_file()
        or not target.resolve().is_relative_to(
            CANDIDATE.resolve()
        )
    ):
        raise RuntimeError("Invalid target file.")

    original_source = target.read_bytes()
    original_hash = sha256(original_source)

    full_source = original_source.decode("utf-8")
    source_lines = full_source.splitlines()

    functions = [
        node for node in ast.walk(ast.parse(full_source))
        if isinstance(node, ast.FunctionDef)
        and node.name == "_generate_ignored_nodes_from_fmt_skip"
    ]

    if len(functions) != 1:
        raise RuntimeError(
            "Expected exactly one _generate_ignored_nodes_from_fmt_skip function."
        )

    function = functions[0]

    start = max(1, function.lineno - 5)
    end = min(len(source_lines), function.end_lineno + 5)

    helper_names = (
        "_find_compound_statement_context",
        "_should_keep_compound_statement_inline",
        "_get_compound_statement_header",
    )

    syntax_tree = ast.parse(full_source)
    helper_context = []

    for helper_name in helper_names:
        matches = [
            node
            for node in syntax_tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == helper_name
        ]

        if len(matches) != 1:
            raise RuntimeError(
                f"Expected exactly one helper: {helper_name}"
            )

        helper = matches[0]

        helper_context.append(
            f"\nREAD-ONLY HELPER: {helper_name}\n"
            + "\n".join(
                f"{number}|{source_lines[number - 1]}"
                for number in range(
                    helper.lineno,
                    helper.end_lineno + 1,
                )
            )
        )

    runtime_context = (
        "\nOBSERVED RUNTIME EVIDENCE:\n"
        'Reproduction: with open("file.txt") as f:'
        "    content = f.read() # fmt: skip\n"
        "Observed syntax tree:\n"
        "with_stmt\n"
        "  NAME: with\n"
        "  asexpr_test\n"
        "    power: open(...)\n"
        "    NAME: as\n"
        "    NAME: f\n"
        "  COLON\n"
        "  simple_stmt\n"
        "    expr_stmt\n"
        "    NEWLINE: # fmt: skip\n"
        "\nObserved ignored nodes:\n"
        "NAME: open\n"
        "LPAR: (\n"
        'STRING: "file.txt"\n'
        "RPAR: )\n"
        "NAME: as\n"
        "NAME: f\n"
        "COLON: :\n"
        "expr_stmt: content = f.read()\n"
        "\nThe original 'with' keyword is absent "
        "from the ignored nodes.\n"
        "These observations were collected from "
        "the unmodified candidate repository.\n"
    )

    source_code = (
        "Line numbers before | are metadata, "
        "not part of the source.\n"
        "Preserve the text after | exactly.\n"
        "Helper functions are provided for investigation "
        "only and must not be modified.\n"
        + runtime_context
        + "\n".join(helper_context)
        + f"\nAUTHORIZED EDIT RANGE: {start}-{end}\n"
        + "\n".join(
            f"{number}|{source_lines[number - 1]}"
            for number in range(start, end + 1)
        )
    )

    operations = {
        "before": ApprovedOperation(
            command=(
                str(python),
                str(TEST_SCRIPT),
            ),
            working_directory=CANDIDATE,
            timeout_seconds=30,
        ),

        "after": ApprovedOperation(
            command=(
                str(python),
                str(TEST_SCRIPT),
            ),
            working_directory=CANDIDATE,
            timeout_seconds=30,
        ),

        "regression": ApprovedOperation(
            command=(
                str(python),
                "-m",
                "pytest",
                "tests/test_format.py",
                "-q",
            ),
            working_directory=CANDIDATE,
            timeout_seconds=120,
        ),
    }

    executor = ControlledExecutor(
        allowed_root=RESEARCH_ROOT,
        operations=operations,
    )

    approved_patch_hash = None

    def persist_evidence(cycle):

        report = {
            "case_id": CASE_ID,
            "experiment_type": "integrated_knowledge_transfer",
            "base_commit": BASE_COMMIT,
            "target_file": TARGET_FILE,
            "original_source_sha256": original_hash,
            "cycle": cycle,
            "execution_evidence": executor.audit_log,
            "git_audit": git_audit,
            "limitations": [
                "Related case MF-001 already present in memory.",
                "Human-supervised correction.",
                "No process-level sandbox.",
                "Causal benefit of knowledge transfer not established.",
                "Full Black test suite not executed.",
            ],
        }

        temporary_path = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=evidence_dir,
                delete=False,
                suffix=".tmp",
            ) as file:

                temporary_path = Path(file.name)

                json.dump(
                    report,
                    file,
                    indent=2,
                    ensure_ascii=False,
                )

                file.flush()
                os.fsync(file.fileno())

            os.replace(
                temporary_path,
                evidence_path,
            )

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def run_operation(operation_id):

        result = executor.execute(
            operation_id,
            human_approved=True,
        )

        print(json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ))

        reference = (
            f"{evidence_path.name}:"
            f"{operation_id}:"
            f"{result['timestamp']}"
        )

        return result, reference

    def assert_baseline():

        status = repository_status()

        if status:
            raise RuntimeError(
                f"Candidate is not clean: {status!r}"
            )

        if git_command(
            "rev-parse", "HEAD"
        ).strip() != BASE_COMMIT:
            raise RuntimeError("Candidate commit changed.")

        if sha256(target.read_bytes()) != original_hash:
            raise RuntimeError("Candidate source changed.")

    def reproduce():

        assert_baseline()

        result, reference = run_operation("before")

        return {
            "result": classify_result(result),
            "execution": result,
            "evidence_references": [reference],
        }

    def check_patch_file(patch_path):

        statistics = git_command(
            "apply",
            "--numstat",
            str(patch_path),
        ).strip().splitlines()

        if len(statistics) != 1:
            raise ValueError(
                "Patch must modify exactly one file."
            )

        fields = statistics[0].split("\t")

        if (
            len(fields) != 3
            or not fields[0].isdigit()
            or not fields[1].isdigit()
            or fields[2] != TARGET_FILE
        ):
            raise ValueError(
                "Unauthorized patch contents."
            )

        if int(fields[0]) + int(fields[1]) == 0:
            raise ValueError(
                "Patch contains no source changes."
            )

        git_command(
            "apply",
            "--check",
            str(patch_path),
        )

    def validate_proposal(proposal):

        assert_baseline()

        temporary_path = None

        try:
            patch = generate_patch(
                proposal=proposal,
                original_source=original_source,
                start=start,
                end=end,
            )

            with NamedTemporaryFile(
                mode="wb",
                dir=evidence_dir,
                suffix=".patch",
                delete=False,
            ) as file:

                temporary_path = Path(file.name)

                file.write(patch.encode("utf-8"))

            try:
                check_patch_file(temporary_path)

            except RuntimeError as error:
                raise ValueError(str(error)) from error

            return {
                "valid": True,
                "correction_patch": patch,
                "patch_sha256": sha256(
                    patch.encode("utf-8")
                ),
            }

        except ValueError as error:

            print(f"\nPATCH BLOCKED: {error}")

            return {
                "valid": False,
                "reason": str(error),
            }

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def approve_correction(report):

        nonlocal approved_patch_hash

        approved_patch_hash = None

        patch = report["correction_patch"]

        try:
            validate_patch_scope(patch)

        except ValueError as error:
            print(f"\nPATCH BLOCKED: {error}")
            return False

        print("\nINVESTIGATION")
        print(report["summary"])

        print("\nPROPOSED CORRECTION")
        print(report["suggested_correction"])

        print("\nPROPOSED PATCH")
        print(patch)

        print("\nUNCERTAINTIES")
        print(json.dumps(
            report["uncertainties"],
            indent=2,
            ensure_ascii=False,
        ))

        print(
            "\nReview the exact patch before approving. "
            "Generated code is not sandboxed."
        )

        approved = input(
            "Approve this exact patch, tests and rollback "
            "on failure? [y/N]: "
        ).strip().lower() == "y"

        if approved:
            approved_patch_hash = sha256(
                patch.encode("utf-8")
            )

        return approved

    def execute_correction(patch):

        nonlocal approved_patch_hash

        validate_patch_scope(patch)

        patch_hash = sha256(
            patch.encode("utf-8")
        )

        if patch_hash != approved_patch_hash:
            raise RuntimeError(
                "Patch does not match human approval."
            )

        approved_patch_hash = None

        assert_baseline()

        patch_path = (
            evidence_dir
            / f"{CASE_ID}_{timestamp}_{patch_hash[:16]}.patch"
        )

        with patch_path.open("xb") as file:
            file.write(patch.encode("utf-8"))

        execution = {
            "status": "incomplete",
            "patch_file": patch_path.name,
            "patch_sha256": patch_hash,
            "after": "not_run",
            "regression": "not_run",
            "evidence_references": [
                patch_path.name,
            ],
            "baseline_restored": False,
        }

        try:

            if sha256(patch_path.read_bytes()) != patch_hash:
                raise RuntimeError("Stored patch changed.")

            check_patch_file(patch_path)

            git_command(
                "apply",
                str(patch_path),
            )

            changed_files = git_command(
                "diff",
                "--name-only",
            ).strip().splitlines()

            if changed_files != [TARGET_FILE]:
                raise RuntimeError(
                    "Unexpected repository modification."
                )

            execution["corrected_source_sha256"] = (
                sha256(target.read_bytes())
            )

            after_result, after_reference = (
                run_operation("after")
            )

            execution["after"] = classify_result(
                after_result
            )

            execution["after_execution"] = after_result

            execution["evidence_references"].append(
                after_reference
            )

            regression_result, regression_reference = (
                run_operation("regression")
            )

            execution["regression"] = classify_result(
                regression_result
            )

            execution["regression_execution"] = (
                regression_result
            )

            execution["evidence_references"].append(
                regression_reference
            )

            if (
                git_command(
                    "rev-parse", "HEAD"
                ).strip() != BASE_COMMIT
                or repository_status() != f"M {TARGET_FILE}"
                or sha256(target.read_bytes())
                != execution["corrected_source_sha256"]
            ):
                raise RuntimeError(
                    "Unexpected repository change during tests."
                )

            execution["status"] = "completed"

        except Exception as error:

            execution["error"] = {
                "type": type(error).__name__,
                "message": str(error),
            }

        finally:

            successful = (
                execution["status"] == "completed"
                and execution["after"] == "passed"
                and execution["regression"] == "passed"
            )

            if not successful:
                execution["baseline_restored"] = False

                try:
                    restored = restore_original(
                        target=target,
                        original_source=original_source,
                        repository_root=CANDIDATE,
                        authorized_target=TARGET_FILE,
                        original_hash=original_hash,
                    )

                    execution["baseline_restored"] = (
                        restored
                        and not repository_status()
                        and git_command("rev-parse", "HEAD").strip()
                        == BASE_COMMIT
                        and sha256(target.read_bytes())
                        == original_hash
                    )

                except Exception as error:
                    execution["rollback_error"] = {
                        "type": type(error).__name__,
                        "message": str(error),
                    }

        return execution

    def approve_evidence(attempt):

        print("\nVALIDATION REVIEW")

        print(json.dumps(
            attempt["validation"],
            indent=2,
        ))

        return input(
            "Approve the reviewed execution evidence? [y/N]: "
        ).strip().lower() == "y"

    def register_learning(case_id, report, validation):
        references = report["knowledge_references"]
        return {
            "status": "pending_review",
            "case_id": case_id,
            "related_case": "MF-001",
            "related_case_referenced": "MF-001" in references,
            "knowledge_references": references,
            "reason": (
                "Knowledge transfer requires human review "
                "before permanent registration."
            ),
        }

    result = run_cycle(
        case_id=CASE_ID,
        description=DESCRIPTION,
        source_code=source_code,
        error_message=ERROR_MESSAGE,
        reproduce=reproduce,
        approve_correction=approve_correction,
        execute_correction=execute_correction,
        approve_evidence=approve_evidence,
        persist_evidence=persist_evidence,
        register_learning=register_learning,
        mode="semantic",
        top_k=3,
        max_attempts=2,
        target_file=TARGET_FILE,
        validate_proposal=validate_proposal,
    )

    print("\nFINAL CYCLE STATUS")
    print(result["status"])

    print("\nLEARNING")
    print(json.dumps(
        result["learning"],
        indent=2,
        ensure_ascii=False,
    ))

    print(f"\nEvidence: {evidence_path}")


if __name__ == "__main__":
    main()
