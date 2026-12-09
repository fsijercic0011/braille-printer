# Braille Printer: project report

A machine that embosses typed text onto paper in Braille. Team: Faruk Sijerčić, Irma
Galijašević and Aysa Nil.

This report brings together, in English, the four documents written for the course: the project
specification, the implementation report, the user guide and the signal overview. The software
sections describe the code as it is in this repository.

A video of the machine printing: [demonstration on YouTube](https://youtu.be/Feju8roK_-w).

## 1. Goal

The aim was to design and build a small CNC machine that takes ordinary Latin text and punches it
into paper as Braille, using a suitable needle. It was meant as an aid for blind and partially
sighted people: a quick way to get any text in Braille.

The machine is a working model built from plywood. It is controlled by a Raspberry Pi, which turns
the text it is given into Braille dots and drives the motors that place them.

## 2. Specification and what was built

The specification set out these functions:

1. **A wooden model:** a plywood frame, chosen for both function and appearance.
2. **Text entry and transfer:** the user types words or sentences on a computer or phone, and the
   text is sent to the machine over MQTT.
3. **Braille embossing:** a needle punches the text into paper or another suitable material.
4. **Motion control:** stepper motors move the needle precisely along three axes (X, Y and Z). An
   alternative design replaces the third axis with a solenoid.

It also listed some optional extras: adjustable embossing depth, and an LCD for a simple user
interface and for following the machine's work.

The planned hardware was a Raspberry Pi 3 B+ as the controller, three stepper motors with three
drivers, the wooden frame and the needle. The planned software was a control program on the Pi
that turns text into stepper commands, with MQTT for wireless transfer of the text.

**What was built** follows the alternative design:

- Two stepper axes move the needle and the paper.
- A solenoid, switched by a relay, does the punching.
- Text is typed into a window on the Raspberry Pi itself.

MQTT, the LCD and adjustable depth were not built.

## 3. Hardware

The machine needs these parts:

| Part | Role |
|---|---|
| Plywood model | the frame |
| 2 stepper motors with their drivers (L298N) | drive the two axes |
| 2 threaded rods (lead screws) | turn motor rotation into movement |
| 4 metal guide rods | keep the moving parts straight |
| 2 motor-to-lead-screw couplers | connect each motor to its lead screw |
| Relay | switches the solenoid |
| Solenoid | punches the dots |
| Power supply (12 V, at least 1.8 A) | powers the motors and the solenoid |
| Raspberry Pi with peripherals | runs the software |

The wiring diagram is in [`hardware/BraillePrinterScheme.pdf`](../hardware/BraillePrinterScheme.pdf)
(Fritzing source: [`BraillePrinterScheme.fzz`](../hardware/BraillePrinterScheme.fzz)).

![Wiring diagram](images/schematic.png)

## 4. How the machine works

The idea is that the machine moves to a position on the paper and punches a dot there. The
problem splits into two parts: how the axes move, and how the solenoid punches.

### 4.1 The axes

Each axis has three things:

- **Two metal guide rods,** which set the direction a part can move: the solenoid holder on one
  axis, the paper holder on the other.
- **A threaded rod** connected to a motor.
- **A nut** built into the moving part, with the threaded rod passing through it.

The guide rods stop the part from turning, so when the threaded rod turns, the part travels along
it. How far it travels depends directly on how many turns the motor makes. The computer sends
the motor digital signals that make it turn. By sending those signals, the computer moves the part
along one axis.

### 4.2 The solenoid

The solenoid punches the dots into the paper, and it is switched through a relay. When the printer
needs to punch a dot, the computer signals the relay to let current through the solenoid. When
current flows through the solenoid, its needle strikes the paper and leaves a dot.

### 4.3 Signals

| Component | Signal type | Purpose |
|---|---|---|
| Motor | digital | the driver receives digital signals that set which coils carry current, which turns the motor |
| Relay | digital | the relay receives a digital signal that lets current through the solenoid |

GPIO pins (BCM numbering):

| Component | Pins |
|---|---|
| x-axis motor driver (carriage with the solenoid) | 6, 13, 19, 26 |
| y-axis motor driver (paper feed) | 12, 16, 20, 21 |
| solenoid relay | 18 |

## 5. Software

The software has three parts: the user interface, the conversion of text into a form the machine
can print, and the communication with the hardware.

### 5.1 User interface

The user interface is a simple window on the computer ([`gui.py`](../braille_printer/gui.py)). It
asks the user to type some text, and then to click the button to print it.

1. Clicking the button locks the window while the text is processed and printed.
2. If the text can't be printed, the window says why and unlocks again.
3. When the page is finished, the user can type the next text.

### 5.2 Text processing

Text processing ([`text.py`](../braille_printer/text.py)) puts the text into the form the printer
needs. It has three steps.

1. **`to_braille_cells`** turns each upper-case letter into lower case with a capital sign in
   front, and puts the number sign in front of every digit. This follows Braille conventions.
2. **`wrap`** splits the text into words and fills them into lines of a fixed length. Every line
   is padded with spaces so all lines are the same length.
3. **`mirror`** reverses every line. The needle punches from the back of the sheet, so the page
   has to be punched right to left to read left to right from the front.

**`layout`** runs the first two steps and first checks that the text can be printed at all. Text
is refused if:

- it is empty;
- it contains a character the printer has no Braille cell for;
- it has a word longer than one line;
- it is too long for one page.

The page size is set by two constants in [`config.py`](../braille_printer/config.py):
`CELLS_PER_LINE` (32 Braille characters per line) and `LINES_PER_PAGE` (25 lines per sheet).

Each character's Braille cell is stored as a 2 × 3 grid of dots in
[`alphabet.py`](../braille_printer/alphabet.py).

### 5.3 Communication with the hardware

The hardware is controlled through three classes in
[`hardware.py`](../braille_printer/hardware.py).

**StepperMotor** steps a motor a given number of steps. It cycles through a fixed sequence of
coil patterns, forwards or backwards depending on the direction. After moving, and when the
program stops, all its pins are set to 0 for safety.

**Axis** is how the rest of the program reaches a motor. It runs the motor and counts how many
steps the motor has gone. With that count it can go back exactly as many steps, to the position
it started from.

**Solenoid** uses the relay in the simplest way: it signals the relay to let current through the
solenoid for a set time, then switches it off.

### 5.4 The printing sequence

The printing sequence in [`printer.py`](../braille_printer/printer.py) coordinates all the parts.
The text from the window is laid out and checked as above, then printed:

1. The outer loop goes through the lines of text.
2. Inside it, a loop goes through the three dot rows of the Braille cells.
3. Inside that, a loop goes through the characters of the line.
4. The innermost loop goes through the two dot columns of each cell. It takes the right-hand
   column first, so the text comes out the right way round.

At every dot position the program looks up the character's cell. A 1 at that row and column
means the needle strikes there; a 0 means it moves on.

After every dot row the x-axis returns to its start and the y-axis moves the paper on to the next
row. When the whole text has been punched, the y-axis also returns to its start.

The step counts and timings were calibrated on the machine. They are all in
[`config.py`](../braille_printer/config.py).

## 6. User guide

1. Clamp a sheet of paper in the printer.
2. Start the program, either by double-clicking the **Braille Printer** icon on the Pi's desktop
   or with `python3 -m braille_printer` (setup is in the [README](../README.md)). The window opens
   and asks for text.
3. Type the text and press **Print**. The printer embosses the page. Wait until the window says it
   is ready again; then you can type the next text.

To try the software without the machine, run `python -m braille_printer --simulate`.
