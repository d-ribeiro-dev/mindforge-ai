"""Execute the human-adjusted regression test proposed by the investigator."""

import black


def test_fmt_skip_annotated_param_preserved():
    src = "def f(x: int): return x # fmt: skip\n"
    result = black.format_str(src, mode=black.Mode(preview=True))
    assert result == src


if __name__ == "__main__":
    test_fmt_skip_annotated_param_preserved()
    print("PASS: Human-adjusted regression test passed.")