from Robot_Class import Robot, Port

# ============================================================
# Mission:           (what this run does)
# Starting position: (where the robot starts)
# Attachment:        (which attachment, and its motor ports)
# Written by:        (names)
#
# Copy this file to Run_7.py (or the next number), then add it
# to menu.py: one import at the top and one line in RUNS.
# ============================================================

def main():
    # List only ports that have a motor plugged in.
    bot = Robot(attach_ports=(Port.B, Port.A))
    bot.gyro_reset()

    # ... your moves here ...

    bot.print_diagnostic_report()


if __name__ == "__main__":
    main()
