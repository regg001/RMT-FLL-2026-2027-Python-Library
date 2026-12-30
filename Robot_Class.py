from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor
from pybricks.parameters import Color, Direction, Port, Stop
from pybricks.robotics import DriveBase
from pybricks.tools import wait, StopWatch


# ============================================================
# Robot Class  FLL 2026-2027
#
# CHANGE LOG (this file):
#   Merged from the two working copies. The newer copy is the
#     base; nothing from the older copy's turn logic or gains
#     was carried over.
#   __init__ accepts optional attach_ports. Each port given is
#     registered with add_attachment(); empty ports are never
#     touched, so a missing motor can't crash startup.
#   turn_point is kept as an alias for turn_tank so older
#     mission files still run.
#   Worst Move in the diagnostic report now prints that move's
#     own signed error (was using the overall bias sign).
#   turn_curve default timeout raised to 2000 ms.
#   Unused sensor imports and the test main() removed.
#   execute() added (ported from SPIKE Prime): drives while up to
#     two attachments move. straight() gained optional start_speed
#     and end_speed; leaving them out drives exactly as before.
#
#   Carried from the newer copy:
#     Speed capped at 100 in all turns (dc() is a percent).
#     Floor fades from full to MIN as error shrinks, and only
#       applies when power pushes toward the target.
#     Derivative is low-pass filtered (D_FILTER).
#     Deadband and settle band share one value (TURN_BAND).
#     Turns end with brake(); straight() ends with hold().
#     turn_pivot uses class constants instead of local gains.
#
# report_card entries are 4-tuples:
#     (move_name, target_angle, final_error, peak_load)
# blackbox.py must unpack 4 values to read them.
# ============================================================

class Robot:
    """Robot control wrapper for motion and PID heading corrections."""

    # ── Wheel Geometry ───────────────────────────────────────────────────────
    WHEEL_DIAMETER = 62.3 #(mm)
    AXLE_TRACK     = 146.05 # old value is 114 (mm)

    # ── Timing ───────────────────────────────────────────────────────────────
    SETTLE_TIME = 300

    # ── Floor Values ─────────────────────────────────────────────────────────
    STR_FLOOR = 25

    TURN_FLOOR       = 23   # tank floor far from target
    TURN_MIN_FLOOR   = 18  # tank floor at target (lowest dc that still rotates)
    PIVOT_FLOOR      = 28
    PIVOT_MIN_FLOOR  = 23
    CURVE_FLOOR      = 28
    CURVE_MIN_FLOOR  = 18
    FLOOR_ZONE       = 4    # degrees over which floor fades from full to MIN

    TURN_BAND = 0.7         # on-target band (deadband + settle check)
    D_FILTER  = 0.6         # derivative smoothing: higher = smoother, slower

    # ── Acceleration Ramp ────────────────────────────────────────────────────
    ACCEL_ZONE      = 100   # wheel degrees to ramp up over
    DECEL_ZONE      = 250   # wheel degrees (~136 mm) to slow down before the end
    STR_STOP_OFFSET = 2     # mm to stop early; set to the average overshoot you measure

    # ── Integral Clamps ──────────────────────────────────────────────────────
    STR_I_CLAMP  = 25
    TURN_I_CLAMP = 10

    # ── Straight PID ─────────────────────────────────────────────────────────
    # Output is a turn rate in deg/s fed to drive_base.drive().
    STR_KP = 7
    STR_KD = 20
    STR_KI = 0.02

    # ── Turn PID (tank) ──────────────────────────────────────────────────────
    TURN_KP = 6.250
    TURN_KD = 14
    TURN_KI = 0.05
    # ── Pivot PID ────────────────────────────────────────────────────────────
    PIVOT_KP = 7
    PIVOT_KD = 14
    PIVOT_KI = 0.05

    # ── Curve Turn PID ───────────────────────────────────────────────────────
    CURVE_KP = 6.835
    CURVE_KD = 12
    CURVE_KI = 0.05

    def __init__(self, left_port=Port.C, right_port=Port.D, attach_ports=()):
        """
        attach_ports: optional list of attachment ports, e.g. (Port.F, Port.B).
        Each is registered with CLOCKWISE direction. For a reversed motor,
        leave it out here and call add_attachment(port, Direction.COUNTERCLOCKWISE).
        """
        self.hub         = PrimeHub()
        self.timer       = StopWatch()
        self.report_card = []
        self.attachments = {}
        self.left_motor  = Motor(left_port,  Direction.COUNTERCLOCKWISE)
        self.right_motor = Motor(right_port, Direction.CLOCKWISE)
        self.drive_base  = DriveBase(
            self.left_motor, self.right_motor,
            wheel_diameter=self.WHEEL_DIAMETER,
            axle_track=self.AXLE_TRACK
        )
        self.drive_base.use_gyro(True)
        for port in attach_ports:
            self.add_attachment(port)

    def add_attachment(self, port, direction=Direction.CLOCKWISE):
        """Register an attachment motor so move_attachment() can use it."""
        self.attachments[port] = Motor(port, direction)

    # ────────────────────────────────────────────────────────────────────────
    # PRIVATE HELPERS
    # ────────────────────────────────────────────────────────────────────────

    def _mm_to_degrees(self, distance_mm):
        """Convert a linear distance in mm to wheel rotation in degrees."""
        circumference = self.WHEEL_DIAMETER * 3.14159
        return abs((distance_mm / circumference) * 360)

    def _peak_load(self):
        """
        Sample the highest motor load across both drive motors.
        Returns a percentage (0-100).
        """
        try:
            left_load  = abs(self.left_motor.load())
            right_load = abs(self.right_motor.load())
            return max(left_load, right_load) / 8.0
        except:
            return 0

    def _apply_floor(self, pwr, error, full_floor, min_floor):
        """
        Zero power inside TURN_BAND. Otherwise enforce a minimum power that
        fades from full_floor down to min_floor as error shrinks inside
        FLOOR_ZONE. Floor only applies when pwr pushes toward the target,
        so the D term can still brake freely.
        """
        if abs(error) < self.TURN_BAND:
            return 0
        fade  = min(1, abs(error) / self.FLOOR_ZONE)
        floor = min_floor + (full_floor - min_floor) * fade
        if abs(pwr) < floor and pwr * error > 0:
            return floor if pwr > 0 else -floor
        return pwr

    # ────────────────────────────────────────────────────────────────────────
    # GYRO HELPERS
    # ────────────────────────────────────────────────────────────────────────

    def get_yaw(self):
        """Return the robot's current heading in degrees from the IMU."""
        return self.hub.imu.heading()

    def get_shortest_error(self, target_angle):
        """
        Return the shortest angular distance between current heading and target.
        Wraps error into -180 to +180 so the robot always takes the short way.
        """
        error = target_angle - self.get_yaw()
        while error > 180:  error -= 360
        while error < -180: error += 360
        return error

    def gyro_reset(self):
        """Reset IMU heading to zero and clear the report card."""
        self.hub.imu.reset_heading(0)
        self.report_card = []
        self.hub.light.on(Color.GREEN)
        wait(300)
        self.hub.light.off()

    def sleepms(self, ms):
        wait(ms)

    def voltage_report(self):
        """Print the current battery level as a percent of 9V."""
        voltage_mV = self.hub.battery.voltage()
        battery = (voltage_mV / 1000) * 100 / 9
        battery = round(battery, 0)
        print(f"Battery voltage: {battery} %")

    # ────────────────────────────────────────────────────────────────────────
    # DIAGNOSTIC LOGGING
    # ────────────────────────────────────────────────────────────────────────

    def log_result(self, move_name, target, peak_load=0):
        """
        Append a move result to the report card.

        report_card entries are 4-tuples:
            (move_name, target_angle, final_error, peak_load)
        """
        final_err = self.get_shortest_error(target)
        self.report_card.append((move_name, round(float(target), 2), final_err, peak_load))

    def print_diagnostic_report(self, run=None, mission=None, voltage=None, elapsed=None):
        """
        Print a formatted post-run report to the terminal.

            bot.print_diagnostic_report(
                run     = box.run_count,
                mission = box.current_mission,
                voltage = box.current_voltage,
                elapsed = box.timer.time()
            )
        """
        if not self.report_card:
            print("No moves recorded yet.")
            return

        W = 52  # report width

        print("\n" + "=" * W)
        print("    MISSION DIAGNOSTIC REPORT")

        if any(v is not None for v in [run, mission, voltage, elapsed]):
            parts = []
            if run     is not None: parts.append("Run #{}".format(run))
            if mission is not None: parts.append(mission)
            if voltage is not None: parts.append("{}mv".format(voltage))
            if elapsed is not None: parts.append("{:.1f}s".format(elapsed / 1000))
            print("    {}".format(" | ".join(parts)))

        print("=" * W)

        print("{:15} | {:7} | {:7} | {:9}".format(
            "MOVE", "TARGET", "ERROR", "PEAK LOAD"))
        print("-" * W)

        worst_err  = 0   # signed error of the worst move
        worst_name = ""
        worst_tgt  = 0

        for name, target, err, peak_load in self.report_card:
            status = "OK" if abs(err) < 0.8 else "CHECK"
            print("{:15} | {:7} | {:+6.2f}° | {:7.0f}%  [{}]".format(
                name, target, err, peak_load, status))
            if abs(err) > abs(worst_err):
                worst_err  = err
                worst_name = name
                worst_tgt  = target

        print("=" * W)
        total_err = sum(abs(e) for _, _, e, _ in self.report_card)
        avg_err   = total_err / len(self.report_card)
        bias      = sum(e for _, _, e, _ in self.report_card)
        avg_load  = sum(l for _, _, _, l in self.report_card) / len(self.report_card)

        print("Total Cumulative Error:    {:.2f}°".format(total_err))
        print("Average Error per Move:    {:.2f}°".format(avg_err))
        print("Net Bias (Systemic Drift): {:+.2f}°".format(bias))
        print("Average Peak Load:         {:.0f}%".format(avg_load))
        print("-" * W)
        print("Worst Move: {} -> {}° | error {:+.2f}°".format(
            worst_name, worst_tgt, worst_err))

        if abs(bias) > 3:
            direction = "RIGHT" if bias > 0 else "LEFT"
            print("WARNING: {} bias of {:.2f}° — check TURN_FLOOR".format(
                direction, abs(bias)))
        else:
            print("Bias within acceptable range.")

        if avg_load > 60:
            print("WARNING: High motor load ({:.0f}%) — check for resistance".format(avg_load))

        if voltage is not None and voltage < 7400:
            print("WARNING: Low battery ({}mv) — consider swapping".format(voltage))

        print("=" * W + "\n")

    # ────────────────────────────────────────────────────────────────────────
    # MOVEMENT METHODS
    # ────────────────────────────────────────────────────────────────────────

    def straight(self, distance_mm, speed, target_heading=None, timeout=10000,
                 start_speed=None, end_speed=None):
        """
        Drive straight for a distance while holding an absolute heading.

        Pass target_heading whenever you know the intended heading
        (e.g. the angle of the turn you just made). If left as None it
        holds whatever heading the robot is at now, which carries any
        leftover turn error into the drive.

        start_speed / end_speed (mm/s) set the lowest speed of the ramp up
        and ramp down. Left as None, both use STR_FLOOR.
        """
        if start_speed is None: start_speed = self.STR_FLOOR
        if end_speed is None:   end_speed   = self.STR_FLOOR
        if target_heading is None:
            target_heading = self.get_yaw()
        direction  = 1 if distance_mm > 0 else -1
        target_deg = self._mm_to_degrees(max(abs(distance_mm) - self.STR_STOP_OFFSET, 0))
        self.left_motor.reset_angle(0)
        self.right_motor.reset_angle(0)
        last_error = self.get_shortest_error(target_heading)
        integral   = 0
        d_filt     = 0
        peak_load  = 0
        max_err    = 0
        self.timer.reset()
        while True:
            current_dist = (abs(self.left_motor.angle()) + abs(self.right_motor.angle())) / 2
            if current_dist >= target_deg: break
            if self.timer.time() > timeout:
                print("WARNING: straight() timed out")
                break
            dist_remaining = target_deg - current_dist
            if current_dist < self.ACCEL_ZONE:
                current_speed = max(start_speed, (current_dist / self.ACCEL_ZONE) * speed)
            elif dist_remaining < self.DECEL_ZONE:
                current_speed = max(end_speed, (dist_remaining / self.DECEL_ZONE) * speed)
            else:
                current_speed = speed
            error    = self.get_shortest_error(target_heading)
            integral = max(min(integral + error, self.STR_I_CLAMP), -self.STR_I_CLAMP)
            d_filt   = self.D_FILTER * d_filt + (1 - self.D_FILTER) * (error - last_error)
            correction = (self.STR_KP * error) + (self.STR_KI * integral) + (self.STR_KD * d_filt)
            self.drive_base.drive(direction * current_speed, correction)
            last_error = error
            peak_load  = max(peak_load, self._peak_load())
            if abs(error) > abs(max_err): max_err = error
            wait(10)
        err_at_stop = self.get_shortest_error(target_heading)
        self.drive_base.stop()
        self.left_motor.hold()
        self.right_motor.hold()
        wait(self.SETTLE_TIME)
        err_settled = self.get_shortest_error(target_heading)
        print("Straight heading: max during drive {:+.2f}° | at stop {:+.2f}° | after settle {:+.2f}°".format(
            max_err, err_at_stop, err_settled))

        traveled_deg = (abs(self.left_motor.angle()) + abs(self.right_motor.angle())) / 2
        traveled_mm  = traveled_deg * self.WHEEL_DIAMETER * 3.14159 / 360
        print("Straight: target {} mm | traveled {:.1f} mm | overshoot {:+.1f} mm".format(
            abs(distance_mm), traveled_mm, traveled_mm - abs(distance_mm)))
        self.log_result("Straight", target_heading, peak_load)

    def turn_tank(self, target_angle, speed=60, timeout=3000):
        """Point turn: both wheels drive in opposite directions."""
        speed        = min(abs(speed), 100)
        last_error   = self.get_shortest_error(target_angle)
        integral     = 0
        d_filt       = 0
        stable_count = 0
        peak_load    = 0
        self.timer.reset()
        while stable_count < 10:
            if self.timer.time() > timeout:
                print("WARNING: turn_tank() timed out")
                break
            error = self.get_shortest_error(target_angle)

            if abs(error) < 2.0:
                integral = 0
            else:
                integral = max(min(integral + error, self.TURN_I_CLAMP), -self.TURN_I_CLAMP)

            d_filt = self.D_FILTER * d_filt + (1 - self.D_FILTER) * (error - last_error)
            pwr = error * self.TURN_KP + integral * self.TURN_KI + d_filt * self.TURN_KD
            pwr = self._apply_floor(pwr, error, self.TURN_FLOOR, self.TURN_MIN_FLOOR)
            pwr = int(max(min(pwr, speed), -speed))

            self.left_motor.dc(pwr)
            self.right_motor.dc(-pwr)

            last_error   = error
            peak_load    = max(peak_load, self._peak_load())
            stable_count = stable_count + 1 if abs(error) < self.TURN_BAND else 0
            wait(10)

        self.left_motor.brake()
        self.right_motor.brake()
        wait(self.SETTLE_TIME)
        self.log_result("Tank Turn", target_angle, peak_load)

    # Older mission files call turn_point(); same method.
    turn_point = turn_tank

    def turn_pivot(self, target_angle, speed=80, pivot_side="left", timeout=5000):
        """Pivot turn: one wheel holds still, the other drives."""
        speed        = min(abs(speed), 100)
        last_error   = self.get_shortest_error(target_angle)
        integral     = 0
        d_filt       = 0
        stable_count = 0
        peak_load    = 0
        self.timer.reset()
        while stable_count < 10:
            if self.timer.time() > timeout:
                print("WARNING: turn_pivot() timed out")
                break
            error = self.get_shortest_error(target_angle)

            if abs(error) < 2.0:
                integral = 0
            else:
                integral = max(min(integral + error, self.TURN_I_CLAMP), -self.TURN_I_CLAMP)

            d_filt = self.D_FILTER * d_filt + (1 - self.D_FILTER) * (error - last_error)
            pwr = error * self.PIVOT_KP + integral * self.PIVOT_KI + d_filt * self.PIVOT_KD
            pwr = self._apply_floor(pwr, error, self.PIVOT_FLOOR, self.PIVOT_MIN_FLOOR)
            pwr = int(max(min(pwr, speed), -speed))

            if pivot_side.lower() == "left":
                self.left_motor.brake()
                self.right_motor.dc(-pwr)
            else:
                self.right_motor.brake()
                self.left_motor.dc(pwr)

            last_error   = error
            peak_load    = max(peak_load, self._peak_load())
            stable_count = stable_count + 1 if abs(error) < self.TURN_BAND else 0
            wait(10)

        self.left_motor.brake()
        self.right_motor.brake()
        wait(self.SETTLE_TIME)
        self.log_result("Pivot Turn", target_angle, peak_load)

    def turn_curve(self, target_angle, speed=60, curve_ratio=0.4, timeout=2000):
        """
        Arc turn using both wheels at different speeds.

        The outer wheel runs at full PID-controlled speed.
        The inner wheel runs at speed * curve_ratio.

        curve_ratio controls the arc shape:
          0.0  ->  inner wheel stopped    (same as pivot turn)
          0.4  ->  gentle arc             (recommended default)
          0.7  ->  wide, gradual sweep
          1.0  ->  straight (no turn)

        Turn direction is locked in ONCE before the loop starts so an
        overshoot can't swap which wheel is outer vs inner.

        A NEGATIVE speed drives the arc BACKWARD. target_angle still means
        the heading you want to end at, so the robot backs up while turning.
        """
        reverse      = speed < 0
        speed        = min(abs(speed), 100)
        curve_ratio  = max(0.0, min(1.0, curve_ratio))
        last_error   = self.get_shortest_error(target_angle)
        integral     = 0
        d_filt       = 0
        stable_count = 0
        peak_load    = 0

        turning_right = last_error > 0

        self.timer.reset()
        while stable_count < 10:
            if self.timer.time() > timeout:
                print("WARNING: turn_curve() timed out")
                break

            error = self.get_shortest_error(target_angle)

            if abs(error) < 2.0:
                integral = 0
            else:
                integral = max(min(integral + error, self.TURN_I_CLAMP), -self.TURN_I_CLAMP)

            d_filt = self.D_FILTER * d_filt + (1 - self.D_FILTER) * (error - last_error)
            pwr = error * self.CURVE_KP + integral * self.CURVE_KI + d_filt * self.CURVE_KD
            pwr = self._apply_floor(pwr, error, self.CURVE_FLOOR, self.CURVE_MIN_FLOOR)
            pwr = int(max(min(pwr, speed), -speed))

            inner_pwr = int(pwr * curve_ratio)

            if not reverse:
                if turning_right:
                    # forward: left = outer, right = inner
                    self.left_motor.dc(pwr)
                    self.right_motor.dc(inner_pwr)
                else:
                    # forward: right = outer, left = inner
                    self.right_motor.dc(-pwr)
                    self.left_motor.dc(-inner_pwr)
            else:
                if turning_right:
                    # backward: right = outer, left = inner (both wheels reverse)
                    self.right_motor.dc(-pwr)
                    self.left_motor.dc(-inner_pwr)
                else:
                    # backward: left = outer, right = inner (both wheels reverse)
                    self.left_motor.dc(pwr)
                    self.right_motor.dc(inner_pwr)

            last_error   = error
            peak_load    = max(peak_load, self._peak_load())
            stable_count = stable_count + 1 if abs(error) < self.TURN_BAND else 0
            wait(10)

        self.left_motor.brake()
        self.right_motor.brake()
        wait(self.SETTLE_TIME)
        self.log_result("Curve Turn", target_angle, peak_load)

    # ────────────────────────────────────────────────────────────────────────
    # ATTACHMENTS
    # ────────────────────────────────────────────────────────────────────────

    def move_attachment(self, port, degrees, speed, wait_done=True, sleep=0, then=Stop.HOLD):
        if port not in self.attachments:
            print("WARNING: Port Not Defined")
            return
        self.attachments[port].run_angle(speed, degrees, then=then, wait=wait_done)
        if not wait_done:
            wait(sleep)

    def move_attachment_stalled(self, port, speed, torque_limit=40):
        if port not in self.attachments:
            print("WARNING: Port Not Defined")
            return
        self.attachments[port].run_until_stalled(speed, then=Stop.HOLD, duty_limit=torque_limit)

    def move_attachment_torque(self, port, speed, timeout=5000):
        """High-torque movement with safety timeout."""
        if port not in self.attachments:
            print("WARNING: Port Not Defined")
            return
        m = self.attachments[port]
        m.run(speed)
        wait(100)  # let it spin up before checking for stall
        self.timer.reset()
        while self.timer.time() < timeout:
            if abs(m.speed()) < 5:
                break
            wait(10)
        m.stop()

    def _wait_attachment(self, port, timeout):
        """Wait until an attachment finishes, stalls, or times out."""
        if port not in self.attachments:
            return
        m = self.attachments[port]
        self.timer.reset()
        while not m.done():
            if m.stalled() or self.timer.time() > timeout:
                print("WARNING: attachment on {} did not reach its target".format(port))
                m.hold()  # stop pushing, hold where it is
                break
            wait(10)

    # ────────────────────────────────────────────────────────────────────────
    # COMBINED MOVES
    # ────────────────────────────────────────────────────────────────────────

    def execute(self, distance_mm, speed, target_heading=None, turn_speed=None,
                a_port=None, a_degrees=0, a_speed=500,
                b_port=None, b_degrees=0, b_speed=500,
                pause=0, align_threshold=1.0,
                start_speed=None, end_speed=None, attach_timeout=3000):
        """
        Start up to two attachments, optionally pause, then drive straight
        while they move. Returns once the drive and both attachments finish.

        distance_mm / speed:   drive distance (mm) and speed (mm/s).
                               Negative distance drives backward.
        target_heading:        heading to hold; None locks the current one.
        turn_speed:            if set (1-100), tank turn to target_heading
                               first when off by more than align_threshold.
        a_/b_ degrees, speed:  attachment angle (deg) and speed (deg/s).
        pause:                 ms to delay the wheels, not the arms.
        start_speed/end_speed: ramp speeds (mm/s), see straight().
        attach_timeout:        max ms to wait per attachment after the drive.

            bot.execute(400, 250, target_heading=0,
                        a_port=Port.F, a_degrees=180, a_speed=500)
        """
        # Lock the heading before the arms move and nudge the robot
        if target_heading is None:
            target_heading = self.get_yaw()

        # 1. Start both attachments in the background
        if a_port is not None:
            self.move_attachment(a_port, a_degrees, a_speed, wait_done=False)
        if b_port is not None:
            self.move_attachment(b_port, b_degrees, b_speed, wait_done=False)

        # 2. Optional pause (delays wheels, not arms)
        if pause > 0:
            wait(pause)

        # 3. Align if asked, then drive
        if turn_speed is not None and abs(self.get_shortest_error(target_heading)) > align_threshold:
            self.turn_tank(target_heading, turn_speed)
        self.straight(distance_mm, speed, target_heading,
                      start_speed=start_speed, end_speed=end_speed)

        # 4. Wait for both attachments to finish before returning
        if a_port is not None:
            self._wait_attachment(a_port, attach_timeout)
        if b_port is not None:
            self._wait_attachment(b_port, attach_timeout)
