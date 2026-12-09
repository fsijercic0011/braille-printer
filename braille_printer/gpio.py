"""Access to the Raspberry Pi's GPIO pins, or a stand-in when there is no Pi.

``load()`` returns the real ``RPi.GPIO`` module. ``load(simulate=True)``
returns ``SimulatedGPIO``, which accepts the same calls and does nothing, so
the printer logic and the GUI run on any computer.
"""


class SimulatedGPIO:
    BCM = 11
    OUT = 0

    def setmode(self, mode):
        pass

    def setwarnings(self, flag):
        pass

    def setup(self, pin, mode):
        pass

    def output(self, pins, values):
        pass

    def cleanup(self):
        pass


def load(simulate=False):
    if simulate:
        return SimulatedGPIO()
    try:
        import RPi.GPIO as GPIO
    except ImportError:
        raise SystemExit(
            "RPi.GPIO isn't available, so this isn't a Raspberry Pi set up for the printer.\n"
            "Run with --simulate to try the software without the machine.")
    return GPIO
