"""Reject incomplete or silently relabelled copies of the declared scenario."""
import copy
import unittest
from perception_trial import validate_cases


class InputCoverage(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for light in ('daylight', 'night'):
            for state in ('red', 'yellow', 'green', 'greenleft', 'redleft'):
                self.rows.append(dict(id='%02d-%s-%s' % (len(self.rows)+1, light, state), expected=state))

    def test_complete(self):
        validate_cases(self.rows)

    def test_missing_case(self):
        with self.assertRaises(ValueError):
            validate_cases(self.rows[:-1])

    def test_duplicate_case(self):
        rows = copy.deepcopy(self.rows); rows[-1] = rows[0]
        with self.assertRaises(ValueError):
            validate_cases(rows)

    def test_changed_state(self):
        rows = copy.deepcopy(self.rows); rows[-1]['expected'] = 'red'
        with self.assertRaises(ValueError):
            validate_cases(rows)

    def test_extra_case(self):
        with self.assertRaises(ValueError):
            validate_cases(self.rows + [dict(id='11-night-red', expected='red')])


if __name__ == '__main__':
    unittest.main()
