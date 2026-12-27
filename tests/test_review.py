from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import review_menus as review


class BothMenus(unittest.TestCase):
    def setUp(self):
        self.config = review.validate_menus()
        self.data = review.read(review.CLAMS / 'web/data/status.json')
        self.fingerprints = review.read(review.donairs.BASELINE)
        self.stamp = self.data['attempted_at']

    def test_full_coverage_and_untouched_editorial_dates(self):
        review.validate_status(self.config, self.data, self.data, int(self.data['status'] == 'error'), self.stamp)
        self.assertEqual({s['id'] for s in self.data['sources']}, {s['id'] for s in self.config})
        status = deepcopy(self.data)
        status['sources'][0]['reviewed_at'] = '1990-01-01'
        with self.assertRaisesRegex(ValueError, 'Changed manual review'):
            review.validate_status(self.config, self.data, status, 0, self.stamp)
        status = deepcopy(self.data)
        status['sources'][0]['resources'].pop()
        with self.assertRaises(ValueError):
            review.validate_status(self.config, self.data, status, 0, self.stamp)
        with self.assertRaises(ValueError):
            review.validate_status(self.config, self.data, self.data, 0, '1990-01-01T00:00:00Z')

    def test_queue_lists_both_menus_and_all_branches_sharing_one_source(self):
        self.fingerprints['pzza-menu'] = '0' * 64
        self.data['sources'][0]['resources'][0]['status'] = 'needs_review'
        queue, failed = review.review_queue(self.data, self.fingerprints, {})
        self.assertTrue(failed)
        self.assertIn('pzza-sackville', queue[0])
        self.assertIn('pzza-howe', queue[0])
        self.assertIn('palladium', queue[1])

    def test_read_failure_preserves_complete_stamp_and_excludes_remote_text_from_issue(self):
        current = deepcopy(self.data)
        current['status'] = current['sources'][0]['status'] = 'error'
        item = current['sources'][0]['resources'][0]
        item.update(status='error', error='untrusted response')
        review.validate_status(self.config, self.data, current, 1, self.stamp)
        queue, failed = review.review_queue(current, self.fingerprints, {})
        self.assertTrue(failed)
        self.assertNotIn('untrusted response', str(queue))
        current['checked_at'] = '1990-01-01T00:00:00Z'
        with self.assertRaises(ValueError):
            review.validate_status(self.config, self.data, current, 1, self.stamp)

    def test_donair_resource_error_cannot_approve_a_new_baseline(self):
        actual, failed = review.donairs.observations(['tonys'], lambda key: 1/0)
        self.assertEqual(actual, {})
        self.assertEqual(failed, {'tonys':'ZeroDivisionError'})
        self.fingerprints.pop('tonys')
        with self.assertRaises(ValueError):
            review.review_queue(self.data, self.fingerprints, {})
        queue, alert = review.review_queue(self.data, self.fingerprints, failed)
        self.assertIn('read failed', queue[0])
        self.assertTrue(alert)
