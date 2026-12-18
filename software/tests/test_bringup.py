"""Offline tests for scripts/bringup.py; no hardware or ticcmd needed."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location(
    'bringup', Path(__file__).resolve().parents[1] / 'scripts' / 'bringup.py')
bringup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bringup)

STATUS = """\
Name:                         Tic T825 Stepper Motor Controller
Serial number:                00123456
Firmware version:             1.06
Last reset:                   Power-on reset
Up time:                      0:01:02

Encoder position:             N/A
Input state:                  Normal
Operation state:              De-energized
Energized:                    No
Homing active:                No
Position uncertain:           Yes

Errors currently stopping the motor:
  - Intentionally de-energized
  - Safe start violation

Target:                       No target
Current position:             0
VIN voltage:                  12.1 V
Step mode:                    1/8 step
Current limit:                704 mA
Forward limit active:         No
Reverse limit active:         Yes

RC pin:
  State:                      Pulled up
  Digital reading:            1
"""

SETTINGS = """\
# Pololu Tic USB Stepper Controller settings file.
product: T825
control_mode: serial
command_timeout: 1000
current_limit: 704
step_mode: 8
rc_config: limit_switch_reverse pullup
auto_homing: false
homing_speed_towards: 10000000
homing_speed_away: 2000000
"""


class ParseTests(unittest.TestCase):
    def test_status_fields_lists_and_nesting(self):
        st = bringup.parse_status(STATUS)
        self.assertEqual(bringup.lookup(st, 'Firmware version'), '1.06')
        self.assertEqual(bringup.first_number(bringup.lookup(st, 'VIN voltage')), 12.1)
        self.assertTrue(bringup.yes(bringup.lookup(st, 'Reverse limit active')))
        self.assertFalse(bringup.yes(bringup.lookup(st, 'Homing active')))
        self.assertEqual(bringup.status_errors(st),
                         ['Intentionally de-energized', 'Safe start violation'])
        self.assertEqual(bringup.lookup(st, 'Digital reading'), '1')
        self.assertEqual(st['rcpin/digitalreading'], '1')

    def test_no_errors(self):
        st = bringup.parse_status('Errors currently stopping the motor: None\n')
        self.assertEqual(bringup.status_errors(st), [])

    def test_good_settings_pass(self):
        results = bringup.check_settings(bringup.parse_settings(SETTINGS))
        self.assertFalse([m for level, m in results if level != 'ok'], results)

    def test_bad_settings_fail(self):
        bad = (SETTINGS.replace('step_mode: 8', 'step_mode: 16')
               .replace('current_limit: 704', 'current_limit: 1500')
               .replace('limit_switch_reverse pullup', 'limit_switch_reverse')
               .replace('command_timeout: 1000', 'command_timeout: 0'))
        failed = [m for level, m in bringup.check_settings(bringup.parse_settings(bad))
                  if level == 'fail']
        self.assertEqual(len(failed), 4, failed)

    def test_missing_setting_warns(self):
        results = bringup.check_settings({'control_mode': 'serial'})
        self.assertTrue(any(level == 'warn' and 'rc_config' in m for level, m in results))


class UnitTests(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(bringup.USTEPS_PER_TOWER_REV, 160000)
        self.assertEqual(bringup.USTEPS_PER_COLUMN, 40000)
        self.assertEqual(bringup.tower_deg_to_usteps(90), 40000)
        self.assertAlmostEqual(bringup.usteps_to_tower_deg(444), 0.999, places=3)

    def test_tic_units(self):
        self.assertEqual(bringup.tic_speed(3000), 30000000)
        self.assertEqual(bringup.tic_accel(3000), 300000)

    def test_angles_wrap(self):
        self.assertAlmostEqual(bringup.angle_diff(10, 350), 20)
        self.assertAlmostEqual(bringup.angle_diff(350, 10), -20)
        self.assertAlmostEqual(bringup.circular_spread([359.9, 0.1]), 0.1, places=6)


class SelectionTests(unittest.TestCase):
    def test_order_and_tic_dependency(self):
        self.assertEqual(bringup.select_tests('home,switch', None), ['tic', 'switch', 'home'])
        self.assertEqual(bringup.select_tests('encoder', None), ['encoder'])
        self.assertEqual(bringup.select_tests('load', None), ['tic', 'load'])
        self.assertNotIn('jog', bringup.select_tests(None, 'jog,index'))
        self.assertEqual(bringup.select_tests('estop', None), ['tic', 'estop'])

    def test_unknown_test(self):
        with self.assertRaises(ValueError):
            bringup.select_tests('motor', None)

    def test_bad_speed_rejected(self):
        with self.assertRaises(SystemExit), patch('sys.stderr'):
            bringup.main(['--speed', '50000'])


class FakeTic:
    def __init__(self, reverse_active):
        self.reverse_active = list(reverse_active)
        self.calls = []

    def status(self):
        active = self.reverse_active.pop(0) if len(self.reverse_active) > 1 else self.reverse_active[0]
        return bringup.parse_status(STATUS.replace(
            'Reverse limit active:         Yes',
            f'Reverse limit active:         {"Yes" if active else "No"}'))

    def __call__(self, *options, **_):
        self.calls.append(options)
        return ''

    def stop(self):
        self.calls.append(('stop',))
        return True


def runner(**overrides):
    args = dict(yes=True, keep_going=False, report=None, bus=1, speed=3000, accel=3000)
    args.update(overrides)
    return bringup.Bringup(SimpleNamespace(**args))


class SwitchTests(unittest.TestCase):
    def test_press_and_release_seen(self):
        b = runner()
        b.tic = FakeTic([False, False, True, True, False])
        with patch('time.sleep'), patch('builtins.print'):
            b.test_switch()

    def test_active_at_rest_fails(self):
        b = runner()
        b.tic = FakeTic([True])
        with patch('builtins.print'), self.assertRaises(bringup.Fail):
            b.test_switch()

    def test_tic_failure_stops_later_tests_and_motor_is_stopped(self):
        b = runner()
        b.tic = FakeTic([False])
        with patch.object(b, 'test_tic', side_effect=bringup.Fail('no Tic')), \
                patch.object(b, 'test_switch') as switch, patch('builtins.print'):
            code = b.run(['tic', 'switch'])
        self.assertEqual(code, 1)
        switch.assert_not_called()
        self.assertIn(('stop',), b.tic.calls)


if __name__ == '__main__':
    unittest.main()
