
import sys

import black


SOURCE = 'with open("file.txt") as f:    content = f.read() # fmt: skip\n'


def main() -> int:
    try:
        mode = black.Mode(preview=True)

        result = black.format_str(SOURCE, mode=mode)

        if result != SOURCE:
            print("FAIL: Protected source was modified.")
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

    print("PASS: Protected source preserved.")
    print("PASS: Formatting is idempotent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
