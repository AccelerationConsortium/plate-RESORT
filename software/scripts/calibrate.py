#!/usr/bin/env python3
"""Home the Plate Resort tower and set the column positions by nudging.

  python3 calibrate.py home      home onto the limit switch, then de-energize
  python3 calibrate.py           home, then nudge and save the column positions
  python3 calibrate.py goto B    home, turn column B to the front, then de-energize

Positions are microsteps from home (0 = the cam just off the switch).
+ is clockwise seen from above. 160,000 usteps = one tower turn; 444 usteps = 1 degree.
The motor stays energized while the prompt is open, so the position is kept.
Ctrl-C or q stops and de-energizes. Needs bringup.py beside this file.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bringup as b  # noqa: E402

CAL_FILE = os.path.expanduser('~/plate_resort_calibration.json')
REV = b.USTEPS_PER_TOWER_REV
COL = b.USTEPS_PER_COLUMN
LETTERS = 'ABCD'
ENC_TOL = 3.0           # motor deg; a skipped step cycle is 7.2
BACKOFF = 1500          # usteps forward off the switch before the slow home
BACKLASH = 1500         # usteps (3.4 deg) backed up past a target before the clockwise approach

HELP = """  +N / -N     nudge N usteps (+ = clockwise from above), e.g. +200, -50
              (-N backs up 3.4 deg extra, then comes forward onto the spot)
  +Nd / -Nd   nudge N degrees, e.g. +1.5d
  a b c d     go to that column's saved position (shortest way; the last motion is
              always clockwise: a move back goes 3.4 deg past, then comes forward)
  s           save this position for the current column (sb = save as column B)
  h           home again
  p           show the saved positions
  q           quit (de-energizes the motor)"""


def load():
    try:
        with open(CAL_FILE, encoding='utf-8') as f:
            cal = json.load(f)
    except (OSError, ValueError):
        cal = {}
    cal.setdefault('column_a_usteps', cal.pop('column1_usteps', 0))
    cal.setdefault('trim_usteps', [0] * b.COLUMNS)
    return cal


def column_position(cal, k):
    return (cal['column_a_usteps'] + (k - 1) * COL + cal['trim_usteps'][k - 1]) % REV


def plan(raw, target, on_switch=False, cw_only=False):
    """Tic positions to visit to reach `target` (0..REV) from the raw Tic position.
    The last motion is always clockwise, so the gearbox backlash is taken up the same
    way every time. A target ahead is reached directly. A target behind is reached by
    backing up past it and coming forward (never below home); with cw_only, or while
    the cam holds the switch (the Tic will not reverse there), by going clockwise the
    long way round, through home."""
    here = raw % REV
    if target >= here:
        return [raw + target - here]
    if on_switch or cw_only:
        return [raw + REV - here + target]
    final = raw - (here - target)
    return [max(raw - here, final - BACKLASH), final]


def plan_back(raw, step):
    """A counter-clockwise nudge the user asked for: back up past the target, then come
    forward onto it, so the last motion is still clockwise. Never below home."""
    home = raw - raw % REV
    final = max(home, raw - step)
    return [max(home, final - BACKLASH), final]


class Calibrate(b.Bringup):
    def position(self):
        return int(b.first_number(b.lookup(self.tic.status(), 'Current position')) or 0)

    def connect(self):
        listing = subprocess.run([self.args.ticcmd, '--list'], capture_output=True, text=True).stdout
        serials = re.findall(r'^\s*(\d+),', listing, re.M)
        if len(serials) != 1 and not self.args.serial:
            raise b.Fail(f'expected one Tic over USB, found {len(serials)}')
        self.serial = self.args.serial or serials[0]
        self.tic = b.Tic(self.args.ticcmd, self.serial)
        vin = b.first_number(b.lookup(self.tic.status(), 'VIN voltage')) or 0
        if vin < 10:
            raise b.Fail(f'VIN {vin:.1f} V: the E-stop loop is open (plug out, E-stop pressed '
                         f'or motor protector tripped)')

    def find_home(self):
        """Fast reverse search for the switch, then the Tic's own slow homing."""
        limit = lambda st: b.yes(b.lookup(st, 'Reverse limit active'))  # noqa: E731
        sign = 1 if self.cw_only else -1
        if not limit(self.tic.status()):
            self.say(f'Turning {"clockwise" if sign > 0 else "counter-clockwise"} to find the '
                     f'limit switch (up to one turn, about 55 s)...')
            self.tic('--halt-and-set-position', 0)
            self.tic('--position', sign * (REV + 5000))
            timeout = 10 + (REV + 5000) / self.args.speed
            try:
                self.wait_until(lambda st: limit(st) or abs(int(b.first_number(
                    b.lookup(st, 'Current position')) or 0)) == REV + 5000,
                                timeout, 'switch search')
            finally:
                self.tic('--halt-and-hold')
            if limit(self.tic.status()):
                self.say('switch found')
            elif abs(self.position()) >= REV + 5000:
                raise b.Fail('the switch did not trip in a full turn: check the cam on the hub '
                             'and the switch height')
            else:
                self.say('ran past the cam; the Tic backs onto it once to home')
        self.tic('--halt-and-set-position', 0)
        if self.cw_only:
            self.say('creeping clockwise off the cam (slow, can take a minute)')
        else:
            self.move_to(BACKOFF, 'back off the switch')
        t0 = time.monotonic()
        self.home()
        self.note('ok', f'homed in {time.monotonic() - t0:.1f} s; position 0 = cam just off the switch')
        try:
            time.sleep(0.3)
            self.home_enc = self.need_encoder().angle()
        except b.Skip as exc:
            self.home_enc = None
            self.note('warn', f'no encoder check: {exc}')
            return
        before = load().get('home_encoder_motor_deg')
        if before is not None:
            d = b.angle_diff(self.home_enc, before)
            self.note('ok' if abs(d) <= ENC_TOL else 'warn',
                      f'home is {d:+.1f} motor deg = {d / b.GEAR_RATIO:+.3f} tower deg from the home '
                      f'at calibration')

    def encoder_check(self):
        """Compare the motor-shaft encoder with where the step count says the motor is."""
        if getattr(self, 'home_enc', None) is None:
            return
        time.sleep(0.3)
        pos = self.position()
        expected = self.home_enc + pos * 360 / b.USTEPS_PER_MOTOR_REV
        err = b.angle_diff(self.need_encoder().angle(), expected % 360)
        msg = (f'encoder {err:+.1f} motor deg from the step count '
               f'(= {err / b.GEAR_RATIO:+.3f} tower deg) at {pos} usteps')
        if abs(err) <= ENC_TOL:
            self.note('ok', msg)
        else:
            self.note('warn', msg + ': steps lost or the motor stalled; home again (h)')

    def goto(self, target):
        """Go to a position in 0..REV. The Tic counts on past one turn; only the
        part within the turn matters."""
        raw = self.position()
        on_switch = b.yes(b.lookup(self.tic.status(), 'Reverse limit active'))
        moves = plan(raw, target % REV, on_switch, self.cw_only)
        if target % REV < raw % REV and moves[-1] > raw:
            self.say('the limit switch is pressed here, so the Tic will not reverse: going '
                     'clockwise the long way round' if on_switch and not self.cw_only
                     else 'clockwise only: going the long way round, through home')
        for i, m in enumerate(moves):
            self.move_to(m, 'back up' if i < len(moves) - 1 else 'move')
        self.encoder_check()
        return target % REV

    def nudge_back(self, step):
        for i, m in enumerate(plan_back(self.position(), step)):
            self.move_to(m, 'move' if i else 'back up')
        self.encoder_check()

    def show(self, cal):
        for k in range(1, b.COLUMNS + 1):
            pos = column_position(cal, k)
            self.say(f'column {LETTERS[k - 1]}: {pos:>6} usteps = {b.usteps_to_tower_deg(pos):7.2f} deg from home '
                     f'(trim {cal["trim_usteps"][k - 1]:+d})')

    def save(self, cal, k, pos):
        if k == 1:
            cal['column_a_usteps'] = pos % REV
        else:
            cal['trim_usteps'][k - 1] = pos - (cal['column_a_usteps'] + (k - 1) * COL)
        cal.update(saved=time.strftime('%Y-%m-%d %H:%M:%S'), tic_serial=self.serial,
                   usteps_per_tower_rev=REV,
                   columns_usteps={LETTERS[i - 1]: column_position(cal, i) for i in range(1, b.COLUMNS + 1)})
        try:
            cal['encoder_motor_deg_at_save'] = round(self.need_encoder().angle(), 2)
            if getattr(self, 'home_enc', None) is not None:
                cal['home_encoder_motor_deg'] = round(self.home_enc, 2)
        except b.Skip:
            pass
        with open(CAL_FILE, 'w', encoding='utf-8') as f:
            json.dump(cal, f, indent=1)
        self.note('ok', f'column {LETTERS[k - 1]} saved at {pos} usteps -> {CAL_FILE}')

    def nudge_loop(self):
        cal = load()
        column = 1
        self.say(HELP)
        self.show(cal)
        while True:
            pos = self.position() % REV
            reply = input(f'  [column {LETTERS[column - 1]}] at {pos} usteps = '
                          f'{b.usteps_to_tower_deg(pos):.2f} deg > ').strip().lower()
            if re.fullmatch(r'[a-d]', reply):          # a..d = go to that column
                reply = f'c{LETTERS.lower().index(reply) + 1}'
            reply = re.sub(r'^s([a-d])$', lambda m: f's{LETTERS.lower().index(m[1]) + 1}', reply)
            if reply in ('q', 'quit'):
                return
            if reply in ('', '?', 'help'):
                self.say(HELP)
            elif reply == 'p':
                self.show(cal)
            elif reply == 'h':
                self.find_home()
            elif re.fullmatch(r'c[1-4]', reply):
                column = int(reply[1])
                self.goto(column_position(cal, column))
            elif re.fullmatch(r's[1-4]?', reply):
                column = int(reply[1]) if len(reply) > 1 else column
                self.save(cal, column, pos)
            elif re.fullmatch(r'[+-]?\d+(\.\d+)?d?', reply):
                step = float(reply.rstrip('d'))
                step = b.tower_deg_to_usteps(step) if reply.endswith('d') else int(step)
                if pos + step < 0:
                    self.say('cannot go below home (the switch is there); home is 0')
                elif step < 0 and b.yes(b.lookup(self.tic.status(), 'Reverse limit active')):
                    self.say('the limit switch is pressed here, so the Tic will not reverse; '
                             'nudge + or go to another column')
                elif step < 0:
                    self.nudge_back(-step)
                else:
                    self.goto(pos + step)
            else:
                self.say('not understood; Enter shows the commands')

    def main(self, mode):
        self.connect()
        self.confirm_motion()
        try:
            with self.tic.keepalive():
                self.energize()
                self.find_home()
                if mode == 'goto':
                    k = LETTERS.index(self.column) + 1
                    pos = self.goto(column_position(load(), k))
                    self.note('ok', f'column {self.column} facing: {pos} usteps = '
                                    f'{b.usteps_to_tower_deg(pos):.2f} deg from home')
                elif mode != 'home':
                    self.nudge_loop()
        finally:
            self.tic.stop()
            self.say('stopped and de-energized')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('mode', nargs='?', default='nudge', choices=['nudge', 'home', 'goto'])
    p.add_argument('column', nargs='?', type=str.upper, choices=list(LETTERS),
                   help='for goto: A, B, C or D')
    p.add_argument('--yes', action='store_true', help='skip the clear-to-move question')
    p.add_argument('--serial')
    p.add_argument('--speed', type=float, default=3000, help='usteps/s (default 3000 = 6.75 tower deg/s)')
    p.add_argument('--accel', type=float, default=3000, help='usteps/s^2 (default 3000)')
    p.add_argument('--cw-only', action='store_true',
                   help='never turn counter-clockwise for column moves or the homing search')
    opts = p.parse_args()
    args = b.parser().parse_args(['--yes'] if opts.yes else [])
    args.serial, args.speed, args.accel = opts.serial, opts.speed, opts.accel
    if opts.mode == 'goto' and not opts.column:
        p.error('goto needs a column: A, B, C or D')
    try:
        cal = Calibrate(args)
        cal.column = opts.column
        cal.cw_only = opts.cw_only
        cal.main(opts.mode)
    except (b.Fail, b.Skip) as exc:
        sys.exit(f'  FAIL  {exc}')
    except KeyboardInterrupt:
        sys.exit('  interrupted')
