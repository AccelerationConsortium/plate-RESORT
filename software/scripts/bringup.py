#!/usr/bin/env python3
"""Interactive bring-up test for the Plate Resort v3 base.

Tests the components one at a time, in the order they depend on each other:

  preflight  manual checks: 12 V polarity, SD-15 5.1 V trim, motor coil pairs
  pi         Pi supply health (under-voltage flags), I2C bus present
  tic        Tic found over USB (W4), status readable, VIN about 12 V, no errors
  settings   saved Tic settings match the v3 bring-up values
  switch     SS-5 home switch on Tic RC (W7): press/release seen by the Tic
  encoder    AS5600 on the Qwiic bus (W5): present, magnet in range, quiet at rest
  jog        motor (W6): small encoder-checked jog, then a visible jog
  estop      E-stop loop (W3, W7): pull the shorting plug; the Tic must report Low VIN,
             refuse a move, and stay still after the plug goes back until --resume
  home       Tic homing on RC (--home rev), repeated to check repeatability
  index      four 90-degree indexes with optional column-offset alignment
  load       repeated 90-degree indexes with a load on the hub; the encoder checks
             for lost steps after every move (no homing needed)

It is meant for a base that is wired but not yet closed up. Motion tests ask for
confirmation first; keep a hand on the rocker switch (B14), which cuts 12 V.

Run on the Pi:  python3 software/scripts/bringup.py [--only switch,encoder]
See hardware/plate-resort/base/ (assembly guide step 17) for the procedure.
"""
import argparse
import contextlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

# v3 motion constants (hardware/plate-resort/base/README.md)
FULL_STEPS_PER_MOTOR_REV = 200
MICROSTEPS = 8
GEAR_RATIO = 100
USTEPS_PER_MOTOR_REV = FULL_STEPS_PER_MOTOR_REV * MICROSTEPS          # 1,600
USTEPS_PER_TOWER_REV = USTEPS_PER_MOTOR_REV * GEAR_RATIO              # 160,000
COLUMNS = 4
USTEPS_PER_COLUMN = USTEPS_PER_TOWER_REV // COLUMNS                   # 40,000

AS5600_ADDR = 0x36
TESTS = ['preflight', 'pi', 'tic', 'settings', 'switch', 'encoder', 'jog', 'estop', 'home', 'index', 'load']
TIC_TESTS = {'tic', 'settings', 'switch', 'jog', 'estop', 'home', 'index', 'load'}
MOTION_TESTS = {'jog', 'estop', 'home', 'index', 'load'}


# ---------------------------------------------------------------- units

def tower_deg_to_usteps(deg):
    return round(deg * USTEPS_PER_TOWER_REV / 360)


def usteps_to_tower_deg(usteps):
    return usteps * 360 / USTEPS_PER_TOWER_REV


def tic_speed(usteps_per_s):
    """Tic speed units are microsteps per 10,000 s."""
    return round(usteps_per_s * 10000)


def tic_accel(usteps_per_s2):
    """Tic acceleration units are microsteps per 100 s^2."""
    return round(usteps_per_s2 * 100)


def angle_diff(a, b):
    """Signed shortest difference a - b in degrees, in (-180, 180]."""
    d = (a - b) % 360
    return d - 360 if d > 180 else d


def circular_spread(degrees):
    """Max deviation (deg) of angles from their circular mean."""
    s = sum(math.sin(math.radians(d)) for d in degrees)
    c = sum(math.cos(math.radians(d)) for d in degrees)
    mean = math.degrees(math.atan2(s, c))
    return max(abs(angle_diff(d, mean)) for d in degrees)


# ---------------------------------------------------------------- parsing

def norm(key):
    return re.sub(r'[^a-z0-9]', '', key.lower())


def parse_status(text):
    """Parse `ticcmd --status [--full]` output into a flat dict.

    Keys are normalized (lowercase, alphanumerics only); nested keys are joined
    with '/', e.g. 'rcpin/digitalreading'. A key followed by '  - item' lines
    maps to a list of items.
    """
    out, stack = {}, []  # stack of (indent, key)
    for raw in text.splitlines():
        if not raw.strip():
            continue
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip()
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if line.startswith('- '):
            if stack:
                parent = stack[-1][1]
                if not isinstance(out.get(parent), list):
                    out[parent] = []
                out[parent].append(line[2:].strip())
            continue
        if ':' not in line:
            continue
        key, _, value = line.partition(':')
        path = '/'.join([k for _, k in stack] + [norm(key)])
        value = value.strip()
        out[path] = value
        stack.append((indent, path))
    return out


def lookup(status, *names):
    """Find a value by normalized key (exact path first, then leaf name)."""
    for name in map(norm, names):
        if name in status:
            return status[name]
    for name in map(norm, names):
        for key, value in status.items():
            if key.rsplit('/', 1)[-1] == name:
                return value
    return None


def yes(value):
    return str(value).strip().lower() in ('yes', 'true', '1')


def first_number(value):
    m = re.search(r'-?\d+(\.\d+)?', str(value or ''))
    return float(m.group()) if m else None


def status_errors(status):
    errors = lookup(status, 'Errors currently stopping the motor')
    if isinstance(errors, list):
        return errors
    if errors and norm(errors) not in ('', 'none'):
        return [errors]
    return []


def parse_settings(text):
    out = {}
    for line in text.splitlines():
        if ':' in line and not line.startswith((' ', '#')):
            key, _, value = line.partition(':')
            out[key.strip()] = value.strip()
    return out


def check_settings(settings, max_current_ma=1000):
    """Compare a Tic settings dict with the v3 bring-up values.

    Returns a list of (level, message) with level 'ok', 'warn' or 'fail'.
    """
    results = []

    def get(key):
        if key not in settings:
            results.append(('warn', f'{key}: not in settings file (verify field name)'))
        return settings.get(key)

    mode = get('control_mode')
    if mode is not None:
        results.append(('ok' if mode == 'serial' else 'fail',
                        f'control_mode: {mode} (want serial = Serial / I2C / USB)'))
    step = get('step_mode')
    if step is not None:
        ok = re.sub(r'[^0-9/]', '', step) in ('8', '1/8')
        results.append(('ok' if ok else 'fail', f'step_mode: {step} (want 8 = 1/8 step)'))
    current = get('current_limit')
    if current is not None:
        ma = int(first_number(current) or 0)
        level = 'fail' if ma > max_current_ma else 'ok' if 500 <= ma <= 800 else 'warn'
        results.append((level, f'current_limit: {ma} mA (bring-up value about 700; '
                               f'motor rated 1000)'))
    timeout = get('command_timeout')
    if timeout is not None:
        ms = int(first_number(timeout) or 0)
        results.append(('ok' if 0 < ms <= 1000 else 'fail',
                        f'command_timeout: {ms} ms (want 1000; 0 disables it)'))
    rc = get('rc_config')
    if rc is not None:
        ok = 'limit_switch_reverse' in rc and 'pullup' in rc
        results.append(('ok' if ok else 'fail',
                        f'rc_config: {rc} (want limit_switch_reverse pullup)'))
    auto = settings.get('auto_homing')
    if auto is not None:
        results.append(('ok' if auto == 'false' else 'warn',
                        f'auto_homing: {auto} (keep false on a bench/loaded machine)'))
    for key in ('homing_speed_towards', 'homing_speed_away'):
        value = settings.get(key)
        if value is not None:
            ups = (first_number(value) or 0) / 10000
            level = 'ok' if 0 < ups <= 4000 else 'warn'
            results.append((level, f'{key}: {value} = {ups:.0f} usteps/s '
                                   f'({usteps_to_tower_deg(ups):.2f} tower deg/s)'))
    return results


# ---------------------------------------------------------------- hardware

class Tic:
    """Thin wrapper over ticcmd. All calls are serialized by a lock so a
    keep-alive thread can run while the main thread waits for the user."""

    def __init__(self, ticcmd, serial):
        self.ticcmd, self.serial = ticcmd, serial
        self.lock = threading.Lock()
        self.keepalive_failed = None

    def __call__(self, *options, timeout=5):
        cmd = [self.ticcmd] + (['-d', self.serial] if self.serial else []) + [str(o) for o in options]
        with self.lock:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if result.returncode:
            raise RuntimeError(f'{" ".join(cmd)} failed: {(result.stderr or result.stdout).strip()}')
        return result.stdout

    def status(self):
        return parse_status(self('--status', '--full'))

    @contextlib.contextmanager
    def keepalive(self, period=0.3):
        """Reset the Tic command timeout in the background (1 s timeout)."""
        stop = threading.Event()

        def run():
            while not stop.wait(period):
                try:
                    self('--reset-command-timeout', timeout=2)
                except Exception as exc:  # reported by the caller
                    self.keepalive_failed = str(exc)

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        try:
            yield
        finally:
            stop.set()
            thread.join(2)

    def stop(self):
        ok = True
        for cmd in ('--halt-and-hold', '--deenergize'):
            try:
                self(cmd)
            except Exception as exc:
                ok = False
                print(f'  !! {cmd} failed: {exc}. Switch off the rocker (B14).', file=sys.stderr)
        return ok


class Encoder:
    def __init__(self, bus_number):
        from smbus2 import SMBus  # pip install smbus2
        self.bus = SMBus(bus_number)

    def read(self):
        status, high, low = self.bus.read_i2c_block_data(AS5600_ADDR, 0x0B, 3)
        agc = self.bus.read_byte_data(AS5600_ADDR, 0x1A)
        mag_h, mag_l = self.bus.read_i2c_block_data(AS5600_ADDR, 0x1B, 2)
        raw = ((high & 0x0F) << 8) | low
        return dict(raw=raw, deg=raw * 360 / 4096, agc=agc,
                    magnitude=((mag_h & 0x0F) << 8) | mag_l,
                    detected=bool(status & 0x20), weak=bool(status & 0x10),
                    strong=bool(status & 0x08))

    def angle(self, samples=10):
        reads = [self.read()['deg'] for _ in range(samples)]
        s = sum(math.sin(math.radians(d)) for d in reads)
        c = sum(math.cos(math.radians(d)) for d in reads)
        return math.degrees(math.atan2(s, c)) % 360

    def close(self):
        self.bus.close()


# ---------------------------------------------------------------- runner

class Skip(Exception):
    pass


class Fail(Exception):
    pass


class Bringup:
    def __init__(self, args):
        self.args = args
        self.tic = None
        self.encoder = None
        self.report = {'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'tests': {}}
        self.notes = []

    # -- console helpers
    def say(self, msg=''):
        print(f'  {msg}', flush=True)

    def note(self, level, msg):
        self.notes.append((level, msg))
        self.say({'ok': 'ok    ', 'warn': 'WARN  ', 'fail': 'FAIL  '}.get(level, '      ') + msg)

    def ask(self, question, default=False):
        if self.args.yes:
            self.say(f'{question} -> yes (--yes)')
            return True
        hint = '[Y/n]' if default else '[y/N]'
        answer = input(f'  ? {question} {hint} ').strip().lower()
        return default if not answer else answer.startswith('y')

    def ask_text(self, question):
        return input(f'  ? {question} ').strip()

    def wait_enter(self, msg):
        input(f'  > {msg} (Enter) ')

    # -- shared Tic helpers
    def need_tic(self):
        if self.tic is None:
            raise Skip('Tic not available (tic test failed or skipped)')
        return self.tic

    def need_encoder(self):
        if self.encoder is None:
            try:
                self.encoder = Encoder(self.args.bus)
                self.encoder.read()
            except ImportError:
                self.encoder = None
                raise Skip('smbus2 not installed: python3 -m pip install smbus2')
            except OSError as exc:
                self.encoder = None
                raise Skip(f'AS5600 not responding at 0x36 on bus {self.args.bus}: {exc}')
        return self.encoder

    def confirm_motion(self):
        if getattr(self, '_motion_ok', False):
            return
        self.say('Motion test. Before continuing:')
        self.say('  - hub and coupling clear of hands, cables and tools')
        self.say('  - hand on the rocker switch (B14); it cuts 12 V to the Tic')
        self.say('  - nothing on the hub that the base is not meant to carry yet')
        if not self.ask('Clear to move the motor?'):
            raise Skip('motion not confirmed')
        tic = self.need_tic()
        tic('--max-speed', tic_speed(self.args.speed))
        tic('--max-accel', tic_accel(self.args.accel))
        tic('--max-decel', tic_accel(self.args.accel))
        self._motion_ok = True

    def energize(self):
        self.tic('--resume')  # energize + exit safe start
        st = self.tic.status()
        errors = status_errors(st)
        if errors:
            raise Fail(f'Tic will not run: {", ".join(errors)}')

    def wait_until(self, done, timeout, what, on_status=None):
        deadline = time.monotonic() + timeout
        while True:
            if self.tic.keepalive_failed:
                raise Fail(f'keep-alive failed: {self.tic.keepalive_failed}')
            st = self.tic.status()
            errors = status_errors(st)
            if errors:
                raise Fail(f'{what}: Tic stopped with {", ".join(errors)}')
            if on_status:
                on_status(st)
            if done(st):
                return st
            if time.monotonic() > deadline:
                hint = ''
                if yes(lookup(st, 'Reverse limit active')):
                    hint = ' (reverse limit active: the Tic will not move in reverse onto the switch)'
                raise Fail(f'{what}: timed out after {timeout:.0f} s{hint}')
            time.sleep(0.1)

    def move_to(self, target, what='move', on_status=None):
        current = int(first_number(lookup(self.tic.status(), 'Current position')) or 0)
        distance = abs(target - current)
        timeout = 5 + 2 * distance / self.args.speed + 2 * self.args.speed / self.args.accel
        self.tic('--position', target)
        return self.wait_until(
            lambda st: int(first_number(lookup(st, 'Current position')) or 0) == target,
            timeout, what, on_status)

    def move_from_below(self, target, backlash=400):
        """Approach target in the forward direction to take up gearbox backlash."""
        current = int(first_number(lookup(self.tic.status(), 'Current position')) or 0)
        if target < current:
            self.move_to(target - backlash, 'backlash approach')
        return self.move_to(target)

    def home(self):
        timeout = self.args.home_timeout
        self.tic('--home', 'rev')
        seen = {'active': False}

        def done(st):
            active = yes(lookup(st, 'Homing active'))
            seen['active'] |= active
            return (seen['active'] or time.monotonic() - t0 > 1) and not active \
                and not yes(lookup(st, 'Position uncertain'))
        t0 = time.monotonic()
        return self.wait_until(done, timeout, 'homing')

    # -- tests -----------------------------------------------------------
    def test_preflight(self):
        self.say('Manual checks with the multimeter (assembly guide step 17).')
        checks = [
            'Motor coil pairs metered: black-green and red-blue each read low ohms, '
            'wired Black A1, Green A2, Red B1, Blue B2?',
            '12 V polarity correct at SD-15 (B9) +Vin/-Vin and at Tic (B7) VIN/GND?',
            'Limit switch (W5): receptacles on C (end tab) and NO (middle tab), NC end tab empty; leads on Tic RC and GND?',
        ]
        for check in checks:
            if not self.ask(check):
                raise Fail(f'not confirmed: {check}')
        value = self.ask_text('Measured 5 V at the pHAT 5V pad with the Pi running '
                              '(volts, blank to skip):')
        if value:
            volts = first_number(value)
            if volts is None:
                self.note('warn', f'could not read "{value}" as a voltage')
            elif 5.0 <= volts <= 5.25:
                self.note('ok', f'pHAT 5V = {volts:.2f} V')
            else:
                raise Fail(f'pHAT 5V = {volts:.2f} V; trim SD-15 to 5.1 V before continuing')
            self.report['pi_5v'] = volts
        else:
            self.note('warn', '5 V not measured')

    def hwmon(self, name):
        """Path of the /sys/class/hwmon device with this name, or None."""
        base = '/sys/class/hwmon'
        for entry in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            with contextlib.suppress(OSError), open(os.path.join(base, entry, 'name')) as f:
                if f.read().strip() == name:
                    return os.path.join(base, entry)
        return None

    def test_pi(self):
        vcgencmd = shutil.which('vcgencmd')
        volt = self.hwmon('rpi_volt')
        if volt and os.path.exists(os.path.join(volt, 'in0_lcrit_alarm')):
            # Readable without the video group (needed by vcgencmd); Pi 4 and Pi 5 kernels.
            with open(os.path.join(volt, 'in0_lcrit_alarm')) as f:
                alarm = f.read().strip()
            if alarm == '1':
                raise Fail('under-voltage alarm set; check SD-15 trim and W3')
            self.note('ok', 'no under-voltage alarm (rpi_volt hwmon)')
            cpu = self.hwmon('cpu_thermal')
            if cpu:
                with contextlib.suppress(OSError), open(os.path.join(cpu, 'temp1_input')) as f:
                    self.note('ok', f'CPU {int(f.read()) / 1000:.1f} C')
        elif vcgencmd:
            out = subprocess.run([vcgencmd, 'get_throttled'], capture_output=True, text=True).stdout
            flags = int(out.strip().split('=')[-1], 16) if '=' in out else None
            if flags is None:
                self.note('warn', f'could not parse get_throttled: {out.strip()}')
            elif flags & 0x1:
                raise Fail(f'under-voltage NOW (throttled={flags:#x}); check SD-15 trim and W3')
            elif flags & 0x10000:
                self.note('warn', f'under-voltage has occurred since boot (throttled={flags:#x})')
            else:
                self.note('ok', f'no under-voltage (throttled={flags:#x})')
            temp = subprocess.run([vcgencmd, 'measure_temp'], capture_output=True, text=True).stdout
            self.note('ok', temp.strip() or 'temperature unavailable')
        else:
            self.note('warn', 'vcgencmd not found (not a Pi?); supply flags not checked')
        dev = f'/dev/i2c-{self.args.bus}'
        if os.path.exists(dev):
            self.note('ok', f'{dev} present')
        elif os.name == 'posix':
            self.note('warn', f'{dev} missing; enable I2C with sudo raspi-config')

    def test_tic(self):
        if not shutil.which(self.args.ticcmd):
            raise Fail(f'{self.args.ticcmd} not found; install the Pololu Tic software')
        listing = subprocess.run([self.args.ticcmd, '--list'], capture_output=True, text=True).stdout
        serials = re.findall(r'^\s*(\d+),', listing, re.M)
        self.say(listing.strip() or '(no devices)')
        if not serials:
            raise Fail('no Tic found over USB; check W4 and that 12 V or USB powers the Tic')
        serial = self.args.serial or serials[0]
        if self.args.serial and self.args.serial not in serials:
            raise Fail(f'Tic {self.args.serial} not in list {serials}')
        if len(serials) > 1 and not self.args.serial:
            raise Fail(f'several Tics found {serials}; pass --serial')
        self.tic = Tic(self.args.ticcmd, serial)
        st = self.tic.status()
        self.report['tic'] = {k: lookup(st, k) for k in ('Name', 'Serial number', 'Firmware version')}
        self.note('ok', f'{lookup(st, "Name")} serial {serial}, firmware {lookup(st, "Firmware version")}')
        if lookup(st, 'Homing active') is None:
            self.note('warn', 'status has no "Homing active"; firmware may predate homing (need 1.06+)')
        vin = first_number(lookup(st, 'VIN voltage'))
        if vin is None:
            self.note('warn', 'VIN voltage not reported')
        elif 11.0 <= vin <= 13.0:
            self.note('ok', f'VIN {vin:.1f} V')
        else:
            raise Fail(f'VIN {vin:.1f} V; expected about 12 V. Check rocker, W1 and W2')
        self.note('ok', f'operation state: {lookup(st, "Operation state")}, '
                        f'energized: {lookup(st, "Energized")}')
        errors = status_errors(st)
        expected = {'safe start violation', 'command timeout', 'intentionally de-energized'}
        unexpected = [e for e in errors if e.lower() not in expected]
        if unexpected:
            raise Fail(f'Tic errors: {", ".join(unexpected)}')
        if errors:
            self.note('ok', f'idle errors (normal before --resume): {", ".join(errors)}')

    def test_settings(self):
        tic = self.need_tic()
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'tic_settings.txt')
            tic('--get-settings', path)
            text = open(path).read()
        if self.args.save_settings:
            with open(self.args.save_settings, 'w') as f:
                f.write(text)
            self.say(f'settings saved to {self.args.save_settings}')
        results = check_settings(parse_settings(text), self.args.max_current)
        for level, msg in results:
            self.note(level, msg)
        self.say('No hold-current setting exists on the T825; the holding current is current_limit.')
        failed = [m for level, m in results if level == 'fail']
        if failed:
            self.say('Fix with Tic Control Center or: ticcmd --get-settings s.txt, edit, '
                     'ticcmd --settings s.txt')
            raise Fail(f'{len(failed)} setting(s) wrong')

    def test_switch(self):
        tic = self.need_tic()

        def active():
            st = tic.status()
            value = lookup(st, 'Reverse limit active')
            if value is None:
                raise Fail('status has no "Reverse limit active"; is rc_config set?')
            return yes(value)

        if active():
            raise Fail('reverse limit already active with the switch released: '
                       'check W5 (NO to RC) and rc_config pullup')
        self.note('ok', 'released: reverse limit inactive')
        for want, prompt in ((True, 'Press and hold the SS-5 lever'), (False, 'Release the lever')):
            self.say(f'{prompt} (15 s)...')
            deadline = time.monotonic() + 15
            while active() != want:
                if time.monotonic() > deadline:
                    raise Fail(f'Tic did not see the switch {"pressed" if want else "released"}')
                time.sleep(0.1)
            self.note('ok', f'{"pressed" if want else "released"}: seen by the Tic on RC')

    def test_encoder(self):
        enc = self.need_encoder()
        r = enc.read()
        self.note('ok' if r['detected'] else 'fail', f'magnet detected: {r["detected"]}')
        if r['weak'] or r['strong']:
            self.note('fail', f'magnet too {"weak (too far)" if r["weak"] else "strong (too close)"}')
        self.note('ok', f'AGC {r["agc"]} (3.3 V range 0-128; aim mid-range), magnitude {r["magnitude"]}')
        reads = [enc.read()['deg'] for _ in range(50)]
        spread = circular_spread(reads)
        self.note('ok' if spread < 0.5 else 'warn',
                  f'angle {reads[-1]:.2f} motor deg, noise at rest +/-{spread:.2f} deg')
        if not r['detected'] or r['weak'] or r['strong']:
            raise Fail('adjust the magnet gap / centring (step 5)')
        if self.ask('Turn the motor by hand? (only if de-energized and the gearbox lets you)'):
            start = enc.angle()
            self.wait_enter('Rotate the motor shaft a little, then stop')
            self.note('ok', f'encoder moved {angle_diff(enc.angle(), start):+.1f} motor deg')

    def test_jog(self):
        tic = self.need_tic()
        self.confirm_motion()
        with tic.keepalive():
            tic('--halt-and-set-position', 0)
            self.energize()
            try:
                enc = self.need_encoder()
            except Skip as exc:
                enc = None
                self.note('warn', f'encoder check skipped: {exc}')
            quarter = USTEPS_PER_MOTOR_REV // 4  # 90 motor degrees
            start = enc.angle() if enc else None
            self.move_to(quarter, 'small jog')
            if enc:
                delta = angle_diff(enc.angle(), start)
                sign = 1 if delta > 0 else -1
                ok = abs(abs(delta) - 90) < 10
                self.note('ok' if ok else 'fail',
                          f'+{quarter} usteps -> encoder {delta:+.1f} motor deg (expect +/-90)')
                self.report['encoder_sign'] = sign
                if not ok:
                    raise Fail('encoder does not follow the motor: lost steps, wrong step mode '
                               'or wrong ratio')
            self.move_to(0, 'small jog back')
            visible = tower_deg_to_usteps(self.args.jog_deg)
            self.say(f'Visible jog: +{self.args.jog_deg} tower deg ({visible} usteps). Watch the hub.')
            self.move_to(visible, 'visible jog')
            answer = self.ask_text('Which way did the hub turn, seen from above? [cw/ccw/none]').lower()
            if answer.startswith('n'):
                raise Fail('hub did not turn: check coupling clamp (B2) and disc (B3)')
            self.report['forward_direction_from_above'] = answer or 'unrecorded'
            self.note('ok', f'forward = {answer or "unrecorded"} from above')
            self.move_to(0, 'visible jog back')
            if not self.ask('Did it move smoothly (no grinding, skipping or rubbing)?', True):
                raise Fail('rough motion reported')

    def test_estop(self):
        """The E-stop socket (W7 shorting plug or an E-stop) and the motor's thermal
        protector are in series in the Tic's 12 V feed (W3). The Tic keeps its logic
        power from USB, so an open loop shows as a Low VIN error that stops the motor.
        A thermal trip looks the same; this test opens the loop at the plug."""
        tic = self.need_tic()
        self.confirm_motion()

        def vin(st):
            return first_number(lookup(st, 'VIN voltage'))

        def low_vin(st):
            return any('low vin' in e.lower() for e in status_errors(st))

        def position(st):
            return int(first_number(lookup(st, 'Current position')) or 0)

        with tic.keepalive():
            tic('--halt-and-set-position', 0)
            self.energize()
            st = tic.status()
            self.note('ok', f'loop closed: VIN {vin(st):.1f} V, no errors, energized')
            self.wait_enter('Pull the shorting plug (or press the E-stop)')
            deadline = time.monotonic() + 2
            while not low_vin(st := tic.status()):
                if time.monotonic() > deadline:
                    raise Fail(f'no Low VIN error with the plug out (VIN {vin(st):.1f} V): '
                               'check W3 runs through E-stop pins 1 and 2')
                time.sleep(0.05)
            self.note('ok', f'plug out: Low VIN reported, VIN {vin(st):.1f} V, '
                            f'energized: {lookup(st, "Energized")}')
            before = position(st)
            try:
                tic('--resume')
            except RuntimeError:
                pass
            tic('--position', before + USTEPS_PER_MOTOR_REV // 4)
            time.sleep(1.5)
            st = tic.status()
            if position(st) != before:
                raise Fail(f'motor moved with the loop open ({before} -> {position(st)} usteps)')
            if not low_vin(st):
                raise Fail('Low VIN cleared with the plug out')
            self.note('ok', 'move refused with the loop open: position unchanged, Low VIN still set')
            self.wait_enter('Put the shorting plug back (or release the E-stop)')
            deadline = time.monotonic() + 3
            while low_vin(st := tic.status()):
                if time.monotonic() > deadline:
                    raise Fail(f'Low VIN still set with the plug back (VIN {vin(st):.1f} V)')
                time.sleep(0.05)
            time.sleep(1.0)
            st = tic.status()
            if position(st) != before:
                raise Fail(f'motor moved by itself when the loop closed ({before} -> {position(st)})')
            self.note('ok', f'plug back: Low VIN cleared, VIN {vin(st):.1f} V, motor still '
                            f'(errors now: {", ".join(status_errors(st)) or "none"})')
            self.energize()
            self.move_to(before + USTEPS_PER_MOTOR_REV // 4, 'move after resume')
            self.move_to(before, 'move back')
            self.note('ok', 'moves again only after --resume')
            self.report['estop'] = 'pass'

    def test_home(self):
        tic = self.need_tic()
        self.confirm_motion()
        self.say('Homing reverse onto the SS-5. This can take up to one full tower turn '
                 'at the homing speed.')
        with tic.keepalive():
            self.energize()
            try:
                enc = self.need_encoder()
            except Skip:
                enc = None
            angles = []
            for i in range(self.args.home_repeats):
                if i:
                    self.move_to(tower_deg_to_usteps(30), 'move away from home')
                t0 = time.monotonic()
                self.home()
                msg = f'home {i + 1}/{self.args.home_repeats} done in {time.monotonic() - t0:.1f} s'
                if enc:
                    angles.append(enc.angle())
                    msg += f', encoder {angles[-1]:.2f} motor deg'
                self.note('ok', msg)
            if len(angles) > 1:
                spread = circular_spread(angles)
                tower = spread / GEAR_RATIO
                self.note('ok' if tower < 0.05 else 'warn',
                          f'home repeatability +/-{spread:.2f} motor deg = +/-{tower:.4f} tower deg '
                          f'(motor side only; excludes backlash)')
                self.report['home_repeatability_tower_deg'] = round(tower, 5)
            self.report['homed'] = True
            if not self.ask('Is the cam resting just off the switch (released)?', True):
                self.note('warn', 'adjust switch height after this test (step 9)')

    def test_index(self):
        tic = self.need_tic()
        self.confirm_motion()
        offsets = [0] * COLUMNS
        trigger = {}
        with tic.keepalive():
            self.energize()
            self.say('Homing first (the motor was de-energized since any earlier test).')
            self.home()
            align = self.ask('Align each column to the pickup position as you go?')
            for k in range(COLUMNS + 1):
                column = k % COLUMNS
                nominal = k * USTEPS_PER_COLUMN
                if k == COLUMNS:
                    def watch(st):
                        if 'pos' not in trigger and yes(lookup(st, 'Reverse limit active')):
                            trigger['pos'] = int(first_number(lookup(st, 'Current position')) or 0)
                    self.move_to(nominal + offsets[0], 'full turn', on_status=watch)
                    if 'pos' in trigger:
                        self.note('ok', f'switch tripped at {trigger["pos"]} usteps on the way round '
                                        f'(home is {USTEPS_PER_TOWER_REV})')
                    ok = self.ask(f'Back at column 1 after one full turn ({nominal} usteps), aligned?', True)
                    self.note('ok' if ok else 'fail', 'full-turn return to column 1')
                    if not ok:
                        raise Fail('full turn does not return to column 1: check ratio, '
                                   'step mode or missed steps')
                    break
                self.move_from_below(nominal + offsets[column])
                self.say(f'Column {column + 1} at {nominal + offsets[column]} usteps '
                         f'({usteps_to_tower_deg(nominal + offsets[column]):.2f} tower deg)')
                while align:
                    reply = self.ask_text('Enter = aligned, or nudge in usteps (e.g. +200, -50; '
                                          f'1 tower deg = {tower_deg_to_usteps(1)}):')
                    if not reply:
                        break
                    step = first_number(reply)
                    if step is None:
                        continue
                    offsets[column] += int(step)
                    self.move_from_below(nominal + offsets[column])
                if not align and not self.ask(f'Column {column + 1} roughly facing the pickup position?', True):
                    raise Fail(f'column {column + 1} misaligned')
            self.say('Re-homing to finish.')
            self.home()
        self.report['columns'] = [
            {'column': i + 1, 'position_usteps': i * USTEPS_PER_COLUMN + offsets[i],
             'offset_usteps': offsets[i],
             'offset_tower_deg': round(usteps_to_tower_deg(offsets[i]), 4)}
            for i in range(COLUMNS)]
        for c in self.report['columns']:
            self.note('ok', f'column {c["column"]}: {c["position_usteps"]} usteps '
                            f'(offset {c["offset_usteps"]:+d} = {c["offset_tower_deg"]:+.3f} deg)')

    def test_load(self):
        """Index 0 -> 360 -> 0 tower degrees in 90-degree moves, repeated, with a load on
        the hub. One index is exactly 25 motor turns, so after every move the motor-shaft
        encoder must read the angle it read at the start. Any lost step shows as an offset
        (one full step = 1.8 motor deg). The encoder is on the motor, so slip in the
        coupling or the hub is checked by eye against a tape mark."""
        tic = self.need_tic()
        enc = self.need_encoder()
        self.say('Put a tape mark across the hub and the deck so you can see if the hub slips.')
        load = self.ask_text('Load on the hub (mass in kg, and where it sits, e.g. "12 kg centred"):')
        self.report['load'] = {'description': load, 'speed_usteps_s': self.args.speed,
                               'accel_usteps_s2': self.args.accel}
        self.confirm_motion()
        tol = self.args.load_tol
        sequence = list(range(1, COLUMNS + 1)) + list(range(COLUMNS - 1, -1, -1))
        errors = []
        with tic.keepalive():
            tic('--halt-and-set-position', 0)
            self.energize()
            ref = enc.angle(samples=20)
            for cycle in range(self.args.load_cycles):
                for k in sequence:
                    t0 = time.monotonic()
                    self.move_to(k * USTEPS_PER_COLUMN, f'cycle {cycle + 1}, {k * 90} deg')
                    took = time.monotonic() - t0
                    time.sleep(0.3)  # settle before reading
                    err = angle_diff(enc.angle(samples=20), ref)
                    errors.append(err)
                    self.say(f'cycle {cycle + 1}: {k * 90:3d} tower deg in {took:4.1f} s, '
                             f'encoder error {err:+.2f} motor deg')
                    if abs(err) > tol:
                        raise Fail(f'encoder off by {err:+.2f} motor deg at {k * 90} tower deg '
                                   f'(limit +/-{tol}): lost steps under load. Lower --speed or '
                                   f'--accel, or raise the current limit')
        worst = max(abs(e) for e in errors)
        moves = len(errors)
        self.note('ok', f'{moves} moves, {moves * 90} tower deg in total; worst encoder error '
                        f'{worst:.2f} motor deg = {worst / GEAR_RATIO:.4f} tower deg')
        self.report['load'].update(moves=moves, worst_error_motor_deg=round(worst, 3))
        if not self.ask('Hub back on its tape mark (no slip at the coupling or hub)?', True):
            raise Fail('hub slipped relative to the motor: check the Oldham clamp (B2) and tongue')
        if not self.ask('Smooth under load (no grinding, skipping, knocking or rubbing)?', True):
            raise Fail('rough motion under load reported')

    # -- main loop
    def run(self, selected):
        results = {}
        try:
            for name in selected:
                print(f'\n== {name} ' + '=' * (60 - len(name)), flush=True)
                self.notes = []
                try:
                    getattr(self, f'test_{name}')()
                    status = 'WARN' if any(l == 'warn' for l, _ in self.notes) else 'PASS'
                    detail = ''
                except Skip as exc:
                    status, detail = 'SKIP', str(exc)
                except Fail as exc:
                    status, detail = 'FAIL', str(exc)
                except subprocess.TimeoutExpired as exc:
                    status, detail = 'FAIL', f'command timed out: {exc.cmd}'
                except RuntimeError as exc:
                    status, detail = 'FAIL', str(exc)
                finally:
                    if name in MOTION_TESTS and self.tic is not None:
                        self.tic.stop()
                if detail:
                    self.say(f'{status}: {detail}')
                results[name] = status
                self.report['tests'][name] = {'status': status, 'detail': detail,
                                              'notes': [m for _, m in self.notes]}
                if status == 'FAIL' and name in ('preflight', 'tic') and not self.args.keep_going:
                    self.say('Stopping: later tests depend on this one (use --keep-going to override).')
                    break
        except KeyboardInterrupt:
            print('\n  Interrupted.')
            results['interrupted'] = 'STOP'
        finally:
            if self.tic is not None:
                with contextlib.suppress(Exception):
                    self.tic('--reset')  # reload saved settings, dropping the temporary speed limits
                self.tic.stop()
            if self.encoder is not None:
                self.encoder.close()
        print('\n== summary ' + '=' * 53)
        for name, status in results.items():
            print(f'  {status:5} {name}')
        if self.args.report:
            with open(self.args.report, 'w') as f:
                json.dump(self.report, f, indent=2)
            print(f'  report written to {self.args.report}')
        return 1 if any(s in ('FAIL', 'STOP') for s in results.values()) else 0


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--only', help='comma-separated tests to run (default: all, in order)')
    p.add_argument('--skip', help='comma-separated tests to skip')
    p.add_argument('--serial', help='Tic serial number (default: the only Tic found)')
    p.add_argument('--ticcmd', default='ticcmd')
    p.add_argument('--bus', type=int, default=1, help='I2C bus of the Qwiic pHAT (default 1)')
    p.add_argument('--speed', type=float, default=3000,
                   help='max speed for motion tests, usteps/s (default 3000 = 6.75 tower deg/s)')
    p.add_argument('--accel', type=float, default=3000, help='accel/decel, usteps/s^2 (default 3000)')
    p.add_argument('--jog-deg', type=float, default=15, help='visible jog, tower degrees (default 15)')
    p.add_argument('--home-repeats', type=int, default=3)
    p.add_argument('--home-timeout', type=float, default=300, help='seconds per homing run')
    p.add_argument('--load-cycles', type=int, default=3,
                   help='load test: round trips of 0 -> 360 -> 0 tower deg (default 3)')
    p.add_argument('--load-tol', type=float, default=1.0,
                   help='load test: max encoder error, motor deg (default 1.0; one full step is 1.8)')
    p.add_argument('--max-current', type=int, default=1000, help='fail above this current_limit, mA')
    p.add_argument('--save-settings', help='also write the Tic settings file here')
    p.add_argument('--report', help='write a JSON report (results, column positions) here')
    p.add_argument('--keep-going', action='store_true', help='continue after preflight/tic failures')
    p.add_argument('--yes', action='store_true',
                   help='answer yes to y/n prompts (including motion); text prompts still ask')
    return p


def select_tests(only, skip):
    chosen = [t.strip() for t in only.split(',')] if only else list(TESTS)
    skipped = {t.strip() for t in skip.split(',')} if skip else set()
    unknown = [t for t in chosen + list(skipped) if t not in TESTS]
    if unknown:
        raise ValueError(f'unknown test(s): {", ".join(unknown)}; choose from {", ".join(TESTS)}')
    chosen = {t for t in chosen if t not in skipped}
    if chosen & (TIC_TESTS - {'tic'}):
        chosen.add('tic')  # every Tic test needs the connection set up
    return [t for t in TESTS if t in chosen]  # keep dependency order


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    if not 0 < args.speed <= 16000:
        p.error('--speed must be in (0, 16000] usteps/s')
    if not 0 < args.accel <= 50000:
        p.error('--accel must be in (0, 50000] usteps/s^2')
    if not 0 < args.jog_deg <= 90:
        p.error('--jog-deg must be in (0, 90]')
    if args.home_repeats < 1:
        p.error('--home-repeats must be at least 1')
    try:
        selected = select_tests(args.only, args.skip)
    except ValueError as exc:
        p.error(str(exc))
    return Bringup(args).run(selected)


if __name__ == '__main__':
    sys.exit(main())
