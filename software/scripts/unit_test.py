#!/usr/bin/env python3
"""Full-unit tests that need the drive running. Motion: keep the tower clear.

  python3 unit_test.py check             read the sensors, no motion
  python3 unit_test.py duty --hours 4    REQ-006 and REQ-014: home, then turn to the next
                                         column once a minute with the motor held between
                                         moves; log temperatures once a minute
  python3 unit_test.py estop             REQ-012: a 90 degree move; open the E-stop loop
                                         mid-move; reports how the shaft stopped

Logs go to ~/b001_logs. Ctrl-C (or kill -INT) stops and de-energizes.
Needs bringup.py and calibrate.py beside this file.
"""
import argparse
import csv
import os
import struct
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bringup as b  # noqa: E402
import calibrate as c  # noqa: E402

AIR_LIMIT = 40.0        # deg C, REQ-014: levels off at or below this
AIR_ABORT = 50.0        # deg C, stop the run; REQ-006 limit is 55
LEVEL_RISE = 1.0        # deg C, largest rise over the last 30 min, REQ-014


def bme280_temperature(bus):
    """Air temperature inside the base, deg C (datasheet section 4.2.3, forced mode)."""
    for addr in (0x76, 0x77):
        try:
            t1, t2, t3 = struct.unpack('<Hhh', bytes(bus.read_i2c_block_data(addr, 0x88, 6)))
        except OSError:
            continue
        bus.write_byte_data(addr, 0xF4, 0x25)
        time.sleep(0.05)
        d = bus.read_i2c_block_data(addr, 0xFA, 3)
        raw = (d[0] << 12) | (d[1] << 4) | (d[2] >> 4)
        v1 = (raw / 16384 - t1 / 1024) * t2
        v2 = (raw / 131072 - t1 / 8192) ** 2 * t3
        return (v1 + v2) / 5120
    raise b.Fail('BME280 not found at 0x76 or 0x77')


def verdict(rows):
    """(passed, text) for REQ-014's air limit from rows of (minutes, air deg C)."""
    peak = max(t for _, t in rows)
    end = rows[-1][0]
    window = [t for m, t in rows if m >= end - 30]
    if end < 60:
        return None, f'peak {peak:.1f} C; too short to judge levelling off'
    k = max(1, min(5, len(window) // 2))
    rise = sum(window[-k:]) / k - sum(window[:k]) / k
    ok = peak <= AIR_LIMIT and rise < LEVEL_RISE
    return ok, f'peak {peak:.1f} C (limit {AIR_LIMIT:.0f}), rise over the last 30 min {rise:+.1f} C (limit {LEVEL_RISE:.0f})'


class UnitTest(c.Calibrate):
    def say(self, msg=''):
        print(f'  {msg}', flush=True)
        if getattr(self, 'log', None):
            self.log.write(f'{time.strftime("%H:%M:%S")}  {msg}\n')
            self.log.flush()

    def sensors(self):
        bus = self.need_encoder().bus
        cpu = alarm = None
        path = self.hwmon('cpu_thermal')
        if path:
            with open(os.path.join(path, 'temp1_input')) as f:
                cpu = int(f.read()) / 1000
        path = self.hwmon('rpi_volt')
        if path:
            with open(os.path.join(path, 'in0_lcrit_alarm')) as f:
                alarm = int(f.read())
        return bme280_temperature(bus), cpu, alarm

    def open_log(self, name):
        folder = os.path.expanduser('~/b001_logs')
        os.makedirs(folder, exist_ok=True)
        stem = os.path.join(folder, time.strftime('%y%m%d_%H%M%S_') + name)
        self.log = open(stem + '.log', 'w', encoding='utf-8')
        return stem

    def check(self):
        self.connect()
        air, cpu, alarm = self.sensors()
        st = self.tic.status()
        self.say(f'air inside {air:.1f} C, CPU {cpu:.1f} C, under-voltage alarm {alarm}, '
                 f'VIN {b.lookup(st, "VIN voltage")}, energized {b.lookup(st, "Energized")}, '
                 f'encoder {self.need_encoder().angle():.1f} motor deg')

    def duty(self, hours, dwell):
        stem = self.open_log('duty')
        self.connect()
        self.sensors()                      # fail before any motion if a sensor is missing
        self.confirm_motion()
        rows, moves, worst = [], 0, 0.0
        try:
            with self.tic.keepalive(), open(stem + '.csv', 'w', newline='', encoding='utf-8') as f:
                out = csv.writer(f)
                out.writerow(['time', 'minutes', 'air_c', 'cpu_c', 'undervoltage', 'vin_v',
                              'column', 'encoder_error_motor_deg'])
                self.energize()
                self.find_home()
                if self.home_enc is None:
                    raise b.Fail('no encoder: lost steps would not be seen')
                cal = c.load()
                self.say(f'duty run: {hours} h, a move every {dwell:.0f} s, motor held between moves')
                t0 = time.monotonic()
                while time.monotonic() - t0 < hours * 3600:
                    tick = time.monotonic()
                    k = moves % b.COLUMNS + 1
                    self.goto(c.column_position(cal, k))
                    moves += 1
                    time.sleep(0.3)
                    expected = (self.home_enc + self.position() * 360 / b.USTEPS_PER_MOTOR_REV) % 360
                    err = b.angle_diff(self.need_encoder().angle(), expected)
                    worst = max(worst, abs(err))
                    if abs(err) > c.ENC_TOL:
                        raise b.Fail(f'encoder {err:+.1f} motor deg from the step count: steps lost')
                    air, cpu, alarm = self.sensors()
                    st = self.tic.status()
                    minutes = (time.monotonic() - t0) / 60
                    rows.append((minutes, air))
                    out.writerow([time.strftime('%Y-%m-%d %H:%M:%S'), f'{minutes:.1f}', f'{air:.2f}',
                                  f'{cpu:.1f}', alarm, b.first_number(b.lookup(st, 'VIN voltage')),
                                  c.LETTERS[k - 1], f'{err:+.1f}'])
                    f.flush()
                    self.say(f'{minutes:6.1f} min  air {air:.1f} C  CPU {cpu:.1f} C')
                    if air > AIR_ABORT:
                        raise b.Fail(f'air inside {air:.1f} C: stopped at the {AIR_ABORT:.0f} C guard')
                    while time.monotonic() - tick < dwell:      # also watches for a stop
                        errors = b.status_errors(self.tic.status())
                        if errors or self.tic.keepalive_failed:
                            raise b.Fail(f'Tic stopped while holding: {errors or self.tic.keepalive_failed} '
                                         '(Low VIN = E-stop loop open or motor protector tripped)')
                        time.sleep(1)
        finally:
            self.tic.stop()
            self.say('stopped and de-energized')
            if rows:
                ok, text = verdict(rows)
                self.say(f'{ {True: "PASS", False: "FAIL", None: "INFO"}[ok] }  {moves} moves in '
                         f'{rows[-1][0]:.0f} min; {text}; worst encoder error {worst:.1f} motor deg')
            self.say(f'log {stem}.csv')

    def estop(self):
        stem = self.open_log('estop')
        self.connect()
        enc = self.need_encoder()
        self.confirm_motion()
        samples, done = [], threading.Event()

        def sample():
            while not done.is_set():
                try:
                    samples.append((time.monotonic(), enc.read()['deg']))
                except OSError:
                    pass
                time.sleep(0.003)

        try:
            with self.tic.keepalive():
                self.tic('--halt-and-set-position', 0)
                self.energize()
                enc0 = enc.angle()
                self.say('Film the plug and the hub together in slow motion.')
                if not self.args.yes:
                    self.wait_enter('Ready? The hub turns 90 deg clockwise for 14 s; pull the plug halfway')
                thread = threading.Thread(target=sample, daemon=True)
                thread.start()
                self.tic('--position', b.USTEPS_PER_COLUMN)
                low = None
                t0 = time.monotonic()
                while time.monotonic() - t0 < 20 and low is None:
                    if any('low vin' in e.lower() for e in b.status_errors(self.tic.status())):
                        low = time.monotonic()
                time.sleep(1.5)
                done.set()
                thread.join(2)
                if low is None:
                    raise b.Fail('the loop was not opened during the move')
                with open(stem + '.csv', 'w', newline='', encoding='utf-8') as f:
                    csv.writer(f).writerows([['t_s', 'motor_deg']] + [[f'{t - t0:.4f}', f'{d:.2f}']
                                                                     for t, d in samples])
                final = samples[-1][1]
                stop = next((t for t, d in reversed(samples) if abs(b.angle_diff(d, final)) > 2), t0)
                pos = self.position()
                err = b.angle_diff(enc.angle(), (enc0 + pos * 360 / b.USTEPS_PER_MOTOR_REV) % 360)
                self.say(f'shaft stopped {stop - low:+.3f} s from the first Low VIN reading')
                self.say(f'controller still answers; position {pos} usteps; encoder {err:+.1f} motor deg '
                         'from it (repeats every 360)')
                self.say('Time from the plug leaving to the hub stopping: read it off the video (limit 0.5 s).')
        finally:
            done.set()
            self.tic.stop()
            self.say('stopped and de-energized; home again before the next move')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('mode', choices=['check', 'duty', 'estop'])
    p.add_argument('--hours', type=float, default=4)
    p.add_argument('--dwell', type=float, default=60, help='seconds from one move to the next')
    p.add_argument('--yes', action='store_true', help='skip the clear-to-move question')
    o = p.parse_args()
    args = b.parser().parse_args(['--yes'] if o.yes else [])
    args.serial, args.speed, args.accel = None, 3000, 3000
    try:
        t = UnitTest(args)
        t.cw_only, t.column = False, None
        if o.mode == 'duty':
            t.duty(o.hours, o.dwell)
        else:
            getattr(t, o.mode)()
    except (b.Fail, b.Skip) as exc:
        sys.exit(f'  FAIL  {exc}')
    except KeyboardInterrupt:
        sys.exit('  interrupted')
