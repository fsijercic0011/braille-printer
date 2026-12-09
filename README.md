# Braille Printer

A Raspberry Pi machine that embosses typed text onto paper in Braille. You type a text in a small
window and press **Print**. A needle on a solenoid then punches the dots into the sheet, one dot
at a time.

We built it as a team project for a university course in 2024. The machine is
a plywood frame with two lead-screw axes made from stepper motors, plus a relay-switched solenoid.

**[▶ Watch the demonstration on YouTube](https://youtu.be/Feju8roK_-w)**

[![Braille Printer demonstration](https://img.youtube.com/vi/Feju8roK_-w/hqdefault.jpg)](https://youtu.be/Feju8roK_-w)

![Wiring diagram](docs/images/schematic.png)

The full write-up (goal, specification, mechanics, software and user guide) is in
[`docs/project-report.md`](docs/project-report.md).

## How it works

```
text ──► layout (text.py) ──► mirrored lines of Braille cells ──► printer.py ──► GPIO
         capital/number signs,                                    x: carriage + needle
         wrap to 32 cells,                                        y: paper feed
         max 25 lines per page                                    z: solenoid strike
```

1. **Layout.** An upper-case letter gets a capital sign (⠠) and a digit gets a number sign (⠼).
   The text is then wrapped on word boundaries into lines of 32 cells, and one sheet holds 25
   lines. Text the machine can't print is refused before anything moves: an unsupported
   character, a word longer than a line, or a text that is too long.
2. **Mirroring.** The needle punches from the back of the sheet, so every line is punched right
   to left. Within each cell the right-hand dot column is punched first, so the page reads
   normally from the front.
3. **Embossing.** For each line, the machine goes through the three dot rows of the cells. For
   each dot position the carriage stops, and the needle strikes twice if there is a dot there.
   The carriage then moves on. At the end of a row the carriage returns to the start and the
   paper advances. When the page is done, the paper feed returns as well.

Each axis is a bipolar stepper behind an L298N driver, driven in full steps. The axis counts its
steps so it can return to its starting point. There are no end-stop switches. Step counts and
timings were calibrated on the machine and live in
[`braille_printer/config.py`](braille_printer/config.py).

### Hardware

| Part | Role |
|---|---|
| Raspberry Pi 3 B+ | runs the software and drives the GPIO pins |
| 2 × stepper motors + 2 × L298N drivers | carriage (x) and paper feed (y), each on a lead screw |
| Relay module + push solenoid | punches the dots |
| 12 V supply (≥ 1.8 A) | powers the motors and the solenoid |
| Plywood frame, 4 guide rods, 2 lead screws, couplers | the mechanics |

GPIO wiring (BCM numbering): x-axis driver inputs on 6, 13, 19 and 26, y-axis on 12, 16, 20
and 21, and the solenoid relay on 18. The Fritzing project is
[`hardware/BraillePrinterScheme.fzz`](hardware/BraillePrinterScheme.fzz).

## Running it

On the Raspberry Pi (Python 3.7 or newer):

```sh
git clone https://github.com/fsijercic0011/braille-printer.git ~/braille-printer
cd ~/braille-printer
pip3 install RPi.GPIO        # usually preinstalled on Raspberry Pi OS
python3 -m braille_printer   # opens the window
```

To start it from the desktop, copy
[`packaging/braille-printer.desktop`](packaging/braille-printer.desktop) to `~/Desktop`. If you
cloned the repository somewhere other than `~/braille-printer`, fix the paths in the file first.

### Without the machine

`--simulate` runs everything without GPIO and without waiting. It draws each row of dots in the
terminal, as seen from the back of the sheet:

```sh
python -m braille_printer --simulate                       # the window
python -m braille_printer --simulate --text "Hello World"  # one page, then exit
```

## Tests

```sh
pip install pytest
python -m pytest
```

`tests/test_matches_original.py` checks the refactored code against the code that ran on the
real machine. It records every GPIO call and every pause while printing sample texts, and the
sequence must be identical to the one the original code produced. That original code is the
first commit in this repository.

## Project layout

```
braille_printer/
  config.py      wiring, page size, step counts and timings
  alphabet.py    the Braille cells
  text.py        validation, wrapping and mirroring
  hardware.py    StepperMotor, Axis, Solenoid
  printer.py     the embossing sequence
  gpio.py        real RPi.GPIO or the simulator
  gui.py         the Tk window
  __main__.py    command line
tests/
hardware/        Fritzing wiring diagram (.fzz and .pdf)
docs/            project report (specification, design, user guide) and images
packaging/       desktop launcher and icon
```

## Limitations

- **Grade 1 Braille only:** the letters a–z, digits, and the characters `, . ? ! '`. There are no
  contractions and no letters with diacritics (č, ć, š, đ, ž).
- A number sign is placed before **every** digit, not once per number as standard Braille does.
  This matches what the machine printed.
- One page per print, and positioning is open-loop. If the motor skips steps, the axis loses its
  place until it is restarted from a known position.
- The original specification also planned MQTT input from a phone, an LCD and a third stepper
  axis. The finished machine uses the window on the Pi and a solenoid in place of the third axis.

## Changes since the course version

The first commit is the code as it was submitted. The refactor keeps the machine's movements
exactly the same, and changes this:

- The code is a Python package with all calibration values in one config module. Text layout,
  hardware and GUI are separate modules.
- Text that can't be printed is refused up front with a message in the window. Before, an
  unsupported character or a word that was too long crashed the print thread halfway and left
  the window disabled for good. A text that was too long silently did nothing.
- A word exactly one line long no longer adds a blank line before it.
- The window is only updated from Tk's own thread.
- A `--simulate` mode runs without the machine, and tests cover the behaviour.

## Team

Faruk Sijerčić, Irma Galijašević and Aysa Nil.

## License

[MIT](LICENSE)
