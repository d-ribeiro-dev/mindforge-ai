import sys
from pathlib import Path

import black


FIXTURE = Path(
    r"F:\mindforge-research\black-fixed-003"
    r"\tests\data\cases\fmtskip_multiple_in_clause.py"
)


def main() -> int:
    try:
        fixture = FIXTURE.read_text(encoding="utf-8")

        source, separator, expected = fixture.partition(
            "\n# output\n"
        )

        if not separator:
            print("ERROR: Invalid regression fixture.")
            return 2

        source = source.strip("\n") + "\n"
        expected = expected.strip("\n") + "\n"

        mode = black.Mode()

        result = black.format_str(source, mode=mode)

        if result != expected:
            print("FAIL: Output differs from expected fixture.")
            return 1

        second_result = black.format_str(result, mode=mode)

        if second_result != result:
            print("FAIL: Formatting is not idempotent.")
            return 1

    except black.parsing.InvalidInput as error:
        print(f"FAIL: Black raised InvalidInput: {error}")
        return 1

    except Exception as error:
        print(f"ERROR: {type(error).__name__}: {error}")
        return 2

    print("PASS: Output matches expected fixture.")
    print("PASS: Formatting is idempotent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())