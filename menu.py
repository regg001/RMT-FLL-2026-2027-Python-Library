import gc

from pybricks.tools import hub_menu, wait

import Run_1
import Run_1_5
import Run_2
import Test_run3
import Run_4
import Run_5
import Run_5B

# ============================================================
# menu.py — FLL 2026-2027 Mission Selector
#
# HOW TO USE:
#   1. Press F5 on THIS file (menu.py) to upload to the hub
#   2. All the run files imported above are uploaded with it
#   3. Use LEFT / RIGHT to scroll through the runs
#   4. Press CENTER to launch the selected run
#   5. When the run finishes, the menu shows again
#      automatically — no re-upload needed
#
# TO ADD A RUN:
#   1. Create the run file (it must have a main() function)
#   2. Import it at the top of this file
#   3. Add a line to RUNS below
#
# REMEMBER: Any time you change a run file, save it and
# re-upload menu.py so the hub gets the latest version.
# ============================================================

# (what the hub shows, run file), in the order they scroll.
# The hub can only show one letter or a number, so Run_1_5 is "A"
# and Run_5B is "B".
RUNS = (
    ("1", Run_1),
    ("A", Run_1_5),
    ("2", Run_2),
    ("3", Test_run3),
    ("4", Run_4),
    ("5", Run_5),
    ("B", Run_5B),
)

while True:
    selected = hub_menu(*[label for label, run in RUNS])

    for label, run in RUNS:
        if label == selected:
            run.main()

    # Force the previous Robot()'s Motor objects to release their
    # ports now, instead of waiting for MicroPython's GC to get to
    # it eventually — otherwise the next run's Motor(...) call can
    # fail with EBUSY because the old ones are still open.
    gc.collect()

    # Let button hardware settle before hub_menu() reads it again.
    wait(300)
