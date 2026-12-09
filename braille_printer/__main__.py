"""Start the printer: ``python -m braille_printer [--simulate] [--text TEXT]``."""

import argparse
import sys

from . import gpio
from .printer import BraillePrinter, ConsolePreview
from .text import BrailleTextError


def main(argv=None):
    parser = argparse.ArgumentParser(prog="braille_printer", description="Emboss text in Braille.")
    parser.add_argument("--simulate", action="store_true",
                        help="run without the machine: no GPIO, no waiting, dots drawn in the terminal")
    parser.add_argument("--text", help="print this text and exit instead of opening the window")
    args = parser.parse_args(argv)

    if args.simulate:
        printer = BraillePrinter(gpio.load(simulate=True), sleep=lambda seconds: None)
    else:
        printer = BraillePrinter(gpio.load())

    def print_text(text):
        printer.print_text(text, preview=ConsolePreview())

    try:
        if args.text is not None:
            try:
                print_text(args.text)
            except BrailleTextError as error:
                print(error, file=sys.stderr)
                return 1
        else:
            from .gui import PrinterWindow
            PrinterWindow(print_text).run()
    except KeyboardInterrupt:
        return 130
    finally:
        printer.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
