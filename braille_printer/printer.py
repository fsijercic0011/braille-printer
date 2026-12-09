"""Drive the machine to emboss one page of text."""

import time

from . import config, text
from .alphabet import ALPHABET
from .hardware import Axis, Solenoid, StepperMotor

# The sheet is punched from the back, so within a cell the right-hand dot
# column (index 1) is punched first.
COLUMN_ORDER = (1, 0)


class BraillePrinter:
    """The whole machine: the carriage (x), the paper feed (y) and the needle.

    ``sleep`` is the pause function, swapped out by the simulator and the
    tests so they don't wait for the real machine's timings.
    """

    def __init__(self, gpio, sleep=time.sleep):
        self.gpio = gpio
        self.sleep = sleep
        gpio.setmode(gpio.BCM)
        gpio.setwarnings(False)
        self.x = Axis(StepperMotor(gpio, config.X_AXIS_PINS, sleep=sleep))
        self.y = Axis(StepperMotor(gpio, config.Y_AXIS_PINS, sleep=sleep))
        self.needle = Solenoid(gpio, config.SOLENOID_PIN, sleep=sleep)

    def print_text(self, plain_text, preview=None):
        """Emboss ``plain_text`` on one sheet, then return to the start.

        Raises text.BrailleTextError before anything moves when the text
        can't be printed. ``preview`` (e.g. ConsolePreview) is told about
        every dot as it is punched. Ctrl+C returns both axes to the start
        before stopping.
        """
        lines = text.mirror(text.layout(plain_text))
        preview = preview or _NoPreview()
        try:
            for line in lines:
                for row in range(3):
                    for cell in line:
                        for column in COLUMN_ORDER:
                            punched = bool(ALPHABET[cell][row][column])
                            if punched:
                                for _ in range(config.SOLENOID_STRIKES):
                                    self.needle.strike()
                            preview.dot(punched)
                            self.sleep(config.DOT_SETTLE_TIME)
                            self.x.forward(config.DOT_PITCH_X_STEPS)
                        preview.cell_end()
                        self.x.forward(config.CELL_GAP_X_STEPS)
                    preview.row_end()
                    self.x.home()
                    self.y.forward(config.DOT_PITCH_Y_STEPS)
                preview.line_end()
                self.y.forward(config.LINE_GAP_Y_STEPS)
            self.y.home()
        except KeyboardInterrupt:
            self.home()
            raise

    def home(self):
        self.x.home()
        self.y.home()

    def shutdown(self):
        self.x.motor.release()
        self.y.motor.release()
        self.needle.release()


class _NoPreview:
    def dot(self, punched):
        pass

    def cell_end(self):
        pass

    def row_end(self):
        pass

    def line_end(self):
        pass


class ConsolePreview(_NoPreview):
    """Draws the dots as they are punched, as seen from the back of the sheet."""

    def __init__(self, write=print):
        self.write = write
        self.row = ""

    def dot(self, punched):
        self.row += "." if punched else " "

    def cell_end(self):
        self.row += "|"

    def row_end(self):
        self.write(self.row)
        self.row = ""

    def line_end(self):
        self.write("")
