"""Turn plain text into the lines of Braille cells the machine embosses."""

from .alphabet import ALPHABET, CAPITAL_SIGN, NUMBER_SIGN
from .config import CELLS_PER_LINE, LINES_PER_PAGE


class BrailleTextError(ValueError):
    """The text can't be printed; the message says why, in words for the user."""


def to_braille_cells(text):
    """Spell ``text`` as Braille cells: a capital sign before every upper-case
    letter and a number sign before every digit."""
    cells = []
    for char in text:
        if char.isupper():
            cells.append(CAPITAL_SIGN + char.lower())
        elif char.isdigit():
            cells.append(NUMBER_SIGN + char)
        else:
            cells.append(char)
    return "".join(cells)


def wrap(text, width=CELLS_PER_LINE):
    """Break ``text`` into lines of exactly ``width`` cells, on word boundaries.

    Any run of whitespace (including newlines) counts as one space.
    """
    lines = []
    line = ""
    for word in text.split():
        if len(word) > width:
            raise BrailleTextError(
                "The word '{}' is longer than one line ({} cells).".format(word, width))
        if not line:
            line = word
        elif len(line) + 1 + len(word) <= width:
            line += " " + word
        else:
            lines.append(line.ljust(width))
            line = word
    if line:
        lines.append(line.ljust(width))
    return lines


def layout(text, width=CELLS_PER_LINE, max_lines=LINES_PER_PAGE):
    """Validate ``text`` and lay it out as the page will read, line by line.

    Raises BrailleTextError when the text is empty, holds characters the
    printer has no cell for, or doesn't fit on one page.
    """
    if not text.strip():
        raise BrailleTextError("There is no text to print.")

    unsupported = sorted({
        char for char in text
        if not char.isspace() and any(cell not in ALPHABET for cell in to_braille_cells(char))
    })
    if unsupported:
        raise BrailleTextError(
            "These characters can't be printed: {}".format(" ".join(unsupported)))

    lines = wrap(to_braille_cells(text), width)
    if len(lines) > max_lines:
        raise BrailleTextError(
            "The text needs {} lines; one page holds {}.".format(len(lines), max_lines))
    return lines


def mirror(lines):
    """Reverse every line. The needle embosses from the back of the sheet, so
    the page is punched right to left to read left to right from the front."""
    return [line[::-1] for line in lines]
