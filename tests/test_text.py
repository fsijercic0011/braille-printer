import pytest

from braille_printer.text import BrailleTextError, layout, mirror, to_braille_cells, wrap


def test_capitals_and_digits_get_their_signs():
    assert to_braille_cells("Hi 42") == "_hi #4#2"


def test_wrap_breaks_on_words_and_pads_lines():
    assert wrap("aaa bbb ccc", width=7) == ["aaa bbb", "ccc    "]
    assert wrap("one\n\ttwo", width=8) == ["one two "]


def test_a_word_exactly_one_line_long_fits():
    assert wrap("abcd", width=4) == ["abcd"]


def test_mirror_reverses_each_line():
    assert mirror(["ab ", "cd "]) == [" ba", " dc"]


@pytest.mark.parametrize("text, message", [
    ("   ", "no text"),
    ("Čaša", "Č š"),
    ("x" * 33, "longer than one line"),
    ("word " * 200, "one page holds 25"),
])
def test_unprintable_text_is_refused_with_a_reason(text, message):
    with pytest.raises(BrailleTextError, match=message):
        layout(text)
