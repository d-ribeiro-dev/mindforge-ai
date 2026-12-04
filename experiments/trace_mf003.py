import sys
import inspect
from pathlib import Path

import black
import black.comments as comments
from black.parsing import lib2to3_parse

ROOT = Path(r"F:\mindforge-research")
CANDIDATE = ROOT / "black-candidate-003"

FIXTURE = (
    ROOT
    / "black-fixed-003"
    / "tests"
    / "data"
    / "cases"
    / "fmtskip_multiple_in_clause.py"
)

EXPECTED_MODULE = CANDIDATE / "src" / "black" / "comments.py"

if Path(comments.__file__).resolve() != EXPECTED_MODULE.resolve():
    raise RuntimeError("Unexpected Black module location.")

fixture = FIXTURE.read_text(encoding="utf-8")
source, separator, _ = fixture.partition("\n# output\n")

if not separator:
    raise RuntimeError("Invalid fixture.")

source = source.strip("\n") + "\n"

WATCHED = {
    "normalize_fmt_off",
    "convert_one_fmt_off_pair",
    "_handle_regular_fmt_block",
    "generate_ignored_nodes",
    "_generate_ignored_nodes_from_fmt_skip",
}

def describe(value):
    if isinstance(value, (list, tuple)):
        return [describe(item) for item in value]

    if hasattr(value, "type") and hasattr(value, "prefix"):
        return {
            "type": value.type,
            "prefix": value.prefix,
            "text": str(value),
            "converted": (
                getattr(
                    value,
                    "fmt_pass_converted_first_leaf",
                    None,
                ) is not None
            ),
        }

    return repr(value)

def trace(frame, event, arg):
    if frame.f_code.co_filename != str(comments.__file__):
        return None

    name = frame.f_code.co_name

    if name not in WATCHED:
        return None

    if (
        event == "line"
        and name == "_generate_ignored_nodes_from_fmt_skip"
        and frame.f_lineno in (617, 619)
    ):
        leaf = frame.f_locals["leaf"]
        comment = frame.f_locals["comment"]

        phase = (
            "BEFORE" if frame.f_lineno == 617 else "AFTER"
        )

        print(f"\nPREFIX TRACE: {phase}")
        print(f"  line: {frame.f_lineno}")
        print(f"  node_id: {id(leaf)}")
        print(f"  node_type: {leaf.type}")
        print(f"  node_value: {leaf.value!r}")
        print(f"  prefix: {leaf.prefix!r}")
        print(f"  consumed: {comment.consumed}")
        print(f"  comment: {comment.value!r}")
        print(f"  newline_count: {leaf.prefix.count(chr(10))}")

    if event == "call":
        print(f"\nCALL: {name}")

        for key in (
            "leaf",
            "comment",
            "ignored_nodes",
            "mode",
        ):
            if key in frame.f_locals:
                print(
                    f"  {key}: "
                    f"{describe(frame.f_locals[key])}"
                )

    elif event == "return":
        print(f"\nRETURN: {name}")
        print(f"  result: {describe(arg)}")

        for key in (
            "ignored_nodes",
            "hidden_value",
            "first",
            "current_node",
            "leaf",
            "comment",
        ):
            if key in frame.f_locals:
                print(
                    f"  {key}: "
                    f"{describe(frame.f_locals[key])}"
                )

    return trace

print("=" * 60)
print("MF-003 RUNTIME DIAGNOSTICS")
print("=" * 60)

print("Black module:", comments.__file__)
print("Black version:", black.__version__)

mode = black.Mode()

print("Preview enabled:", mode.preview)

print("\nORIGINAL INPUT")
print(source)

tree = lib2to3_parse(source)

print("\nORIGINAL SYNTAX TREE LEAVES")

for index, leaf in enumerate(tree.leaves()):
    print(index, describe(leaf))


print("\nFULL FORMATTING TRACE")

sys.settrace(trace)

try:
    result = black.format_str(source, mode=mode)
    print("\nFORMATTING RESULT")
    print(result)
except Exception as exc:
    print("\nFORMATTING FAILURE")
    print(type(exc).__name__, str(exc))
finally:
    sys.settrace(None)

print("\nDIAGNOSTICS COMPLETED")
