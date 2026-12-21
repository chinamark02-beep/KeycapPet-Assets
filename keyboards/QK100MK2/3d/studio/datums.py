"""Common X datums (mm) for the key centres and machined front panel."""
PITCH = 19.05
CASE_W, CASE_H = 415.05, 130.81
# From 12.jpg (rotated CCW): ~172 px/U, 2934 to 3326 px Del to Num.
# Estimate only the separated bay. Continuous keys always use multiples of U.
BAY_PITCHES = 2.28
# 25.jpg is registered on the right edge. Keep the number pad, display and
# strip located on that datum. A symmetric body fit shifts the 9 landmarks.
NUM_X = 344.15
NAV_X = round(NUM_X - BAY_PITCHES * PITCH, 4)
MAIN_X = round(NAV_X - 15 * PITCH, 4)
# Register local feature drawings without moving the measured right panel.
DX = dict(main=round(MAIN_X - 13.531, 4),
          nav=round(NAV_X - 301.50, 4),
          num=round(NUM_X - 344.15, 4), screen=0.)
