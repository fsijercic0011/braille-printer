# Braille Printer

A Raspberry Pi machine that embosses typed text onto paper in Braille. You type a text in a small
window and press **Print**. A needle on a solenoid then punches the dots into the sheet, one dot
at a time.

We built it as a team project for a university course in 2024. The machine is
a plywood frame with two lead-screw axes made from stepper motors, plus a relay-switched solenoid.

![The Braille printer with a sheet of paper loaded](docs/images/machine.jpg)

**[▶ Watch it print on YouTube](https://youtu.be/Feju8roK_-w)**

[![Braille Printer demonstration](https://img.youtube.com/vi/Feju8roK_-w/hqdefault.jpg)](https://youtu.be/Feju8roK_-w)

<table>
  <tr>
    <td width="50%"><img src="docs/images/needle.jpg" alt="The needle punching a dot"></td>
    <td width="50%"><img src="docs/images/result-angle.jpg" alt="Embossed dots seen at an angle"></td>
  </tr>
  <tr>
    <td align="center">The needle punching a dot</td>
    <td align="center">The embossed dots, at an angle</td>
  </tr>
</table>

![A printed line of Braille, seen from above](docs/images/result-top.jpg)

The full write-up (design, mechanics, software and user guide) is in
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

![Wiring diagram](docs/images/schematic.png)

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

The tests run on any computer, without the hardware. `tests/test_motion_sequence.py` records
every GPIO call and every pause while printing sample texts. It compares them with the sequence
the machine was calibrated with, so any change to how the machine moves shows up as a failing
test.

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
docs/            project report (design, mechanics, user guide) and photos
packaging/       desktop launcher and icon
```

## Supported text

- Uncontracted (grade 1) Braille: the letters a–z, the digits 0–9, and `, . ? ! '`. Capital
  letters get a capital sign.
- Every digit gets its own number sign, so `42` is printed as ⠼⠙⠼⠃.
- Up to 32 characters per line and 25 lines per page, one page per print. The window explains
  when a text doesn't fit or uses characters outside this set.
- Positioning is open-loop (no end-stop switches). Each print starts and ends with the carriage
  and the paper feed in their starting position.

## Team

Faruk Sijerčić, Irma Galijašević and Aysa Nil.

## License

[MIT](LICENSE)
