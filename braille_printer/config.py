"""Machine constants: wiring, page size, step counts and timings.

The values were tuned on the physical printer. Changing them changes where
the dots land, so treat them as calibration data, not as tidy round numbers.
"""

# --- Wiring (BCM numbering), see hardware/BraillePrinterScheme.pdf ----------
X_AXIS_PINS = (6, 13, 19, 26)   # L298N inputs for the carriage (solenoid) motor
Y_AXIS_PINS = (12, 16, 20, 21)  # L298N inputs for the paper-feed motor
SOLENOID_PIN = 18               # relay that switches the solenoid

# --- Page layout -----------------------------------------------------------
CELLS_PER_LINE = 32  # Braille cells that fit on one line
LINES_PER_PAGE = 25  # lines that fit on one sheet

# --- Movement, in motor steps ------------------------------------------------
DOT_PITCH_X_STEPS = 181    # carriage advance after every dot column
CELL_GAP_X_STEPS = 50      # extra carriage advance after every cell
DOT_PITCH_Y_STEPS = 400    # paper advance after every dot row
LINE_GAP_Y_STEPS = 800     # extra paper advance after every line of text

# --- Timing, in seconds ------------------------------------------------------
STEP_DELAY = 0.0032        # pause between stepper steps
SOLENOID_ON_TIME = 0.5     # how long the needle is held down
SOLENOID_OFF_TIME = 0.5    # settle time after releasing the needle
SOLENOID_STRIKES = 2       # strikes per dot, so the dot is embossed deep enough
DOT_SETTLE_TIME = 0.5      # pause at every dot position before moving on
