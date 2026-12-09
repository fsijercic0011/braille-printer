"""The moving parts: two stepper-driven axes and the embossing solenoid."""

import time

from . import config


class StepperMotor:
    """A bipolar stepper behind an L298N driver, driven in full steps."""

    SEQUENCE = (
        (1, 0, 1, 0),
        (0, 1, 1, 0),
        (0, 1, 0, 1),
        (1, 0, 0, 1),
    )

    def __init__(self, gpio, pins, step_delay=config.STEP_DELAY, sleep=time.sleep):
        self.gpio = gpio
        self.pins = list(pins)
        self.step_delay = step_delay
        self.sleep = sleep
        self.direction = 1
        self.phase = 0
        for pin in self.pins:
            gpio.setup(pin, gpio.OUT)
            gpio.output(pin, 0)

    def set_direction(self, direction):
        self.direction = 1 if direction > 0 else -1

    def step(self, steps):
        """Turn ``steps`` steps in the current direction, then release the coils."""
        for _ in range(steps):
            self.phase = (self.phase + self.direction) % len(self.SEQUENCE)
            self.gpio.output(self.pins, list(self.SEQUENCE[self.phase]))
            self.sleep(self.step_delay)
        self.gpio.output(self.pins, [0, 0, 0, 0])

    def release(self):
        for pin in self.pins:
            self.gpio.output(pin, 0)


class Axis:
    """One axis on a lead screw. It remembers how far it has travelled from
    where it started, so it can return there."""

    def __init__(self, motor):
        self.motor = motor
        self.position = 0

    def forward(self, steps):
        self.position += steps
        self.motor.step(steps)

    def home(self):
        self.motor.set_direction(-1)
        self.motor.step(self.position)
        self.motor.set_direction(1)
        self.position = 0


class Solenoid:
    """The needle, switched through a relay."""

    def __init__(self, gpio, pin, sleep=time.sleep):
        self.gpio = gpio
        self.pin = pin
        self.sleep = sleep
        gpio.setup(pin, gpio.OUT)

    def strike(self):
        self.gpio.output(self.pin, 1)
        self.sleep(config.SOLENOID_ON_TIME)
        self.gpio.output(self.pin, 0)
        self.sleep(config.SOLENOID_OFF_TIME)

    def release(self):
        self.gpio.output(self.pin, 0)
