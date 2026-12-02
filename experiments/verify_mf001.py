import sys

import black


SOURCE = "def f(x: int): return x # fmt: skip\n"


def main() -> int:
    try:
        result = black.format_str(
            SOURCE,
            mode=black.Mode(preview=True),
        )
    except AssertionError:
        print("FAIL: Black raised AssertionError.")
        return 1
    except Exception as error:
        print(f"ERROR: {type(error).__name__}: {error}")
        return 2

    if result != SOURCE:
        print("FAIL: Protected source was modified.")
        return 1

    print("PASS: Protected source preserved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())