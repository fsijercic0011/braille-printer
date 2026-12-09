"""The refactor must move the machine exactly like the code that was built and
tested on the real printer (the first commit in this repository).

Every GPIO call and every pause is recorded while printing a few sample texts
and compared, as a SHA-256 of the whole sequence, with the sequence the
original code produced against the same recorder.
"""

import hashlib

import pytest

from braille_printer.printer import BraillePrinter, ConsolePreview


class RecordingGPIO:
    BCM = 11
    OUT = 0

    def __init__(self):
        self.events = []

    def _norm(self, value):
        return tuple(value) if isinstance(value, (list, tuple)) else value

    def setmode(self, mode):
        self.events.append(("setmode", mode))

    def setwarnings(self, flag):
        self.events.append(("setwarnings", flag))

    def setup(self, pin, mode):
        self.events.append(("setup", self._norm(pin), mode))

    def output(self, pins, values):
        self.events.append(("output", self._norm(pins), self._norm(values)))

    def sleep(self, seconds):
        self.events.append(("sleep", seconds))


def digest(events):
    return hashlib.sha256(repr(events).encode()).hexdigest()


ORIGINAL_SETUP = [
    ("setmode", 11), ("setwarnings", False),
    ("setup", 6, 0), ("output", 6, 0), ("setup", 13, 0), ("output", 13, 0),
    ("setup", 19, 0), ("output", 19, 0), ("setup", 26, 0), ("output", 26, 0),
    ("setup", 12, 0), ("output", 12, 0), ("setup", 16, 0), ("output", 16, 0),
    ("setup", 20, 0), ("output", 20, 0), ("setup", 21, 0), ("output", 21, 0),
    ("setup", 18, 0),
]

ORIGINAL_RUNS = [
    ("a", 166704, "aa5d1ec7f17158a19314591eda80ed15aa0145c01887ad1e74355b1751633b47"),
    ("Hello World 2024", 167168, "053dd7bafafa2af41924915b203290c3840cc95b39818a0adba81d1e20de8c67"),
    ("The quick brown fox jumps over the lazy dog. Is it 42? Yes, it's true!", 501534,
     "0998ccc23b37d46fd4e3628402ebe6c164645d787e5bcd65e88aeccdf063a28a"),
]


def make_printer():
    gpio = RecordingGPIO()
    return gpio, BraillePrinter(gpio, sleep=gpio.sleep)


def test_setup_matches_original():
    gpio, _ = make_printer()
    assert gpio.events == ORIGINAL_SETUP


@pytest.mark.parametrize("text, length, sha256", ORIGINAL_RUNS)
def test_printing_matches_original(text, length, sha256):
    gpio, printer = make_printer()
    gpio.events.clear()
    printer.print_text(text)
    assert len(gpio.events) == length
    assert digest(gpio.events) == sha256


def test_preview_matches_original():
    _, printer = make_printer()
    out = []
    printer.print_text("a", preview=ConsolePreview(write=out.append))
    blank = "  |" * 32
    assert out == ["  |" * 31 + " .|", blank, blank, ""]
