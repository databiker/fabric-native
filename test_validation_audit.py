"""Exercise the synthetic fault checks in the repository's normal test run."""
import unittest
from unittest.mock import patch

from tools import validation_audit


class ValidationAuditTests(unittest.TestCase):
    def test_intended_assertions_catch_all_faults(self):
        report = validation_audit.audit()
        self.assertEqual(len(report), 5)
        self.assertEqual(set(report.values()), {'caught'}, report)

    def test_surviving_defect_and_stale_probe_are_distinct(self):
        faults = {
            'survives': ('silver/transformations/customer.sql', 'updated_at DESC',
                         'updated_at ASC', 'test_duplicate_shortcut'),
            'stale': ('demo.py', 'obsolete_statement()', 'pass', 'test_orphan'),
            'missing_test': ('silver/transformations/customer.sql', 'updated_at DESC',
                             'updated_at ASC', 'test_missing_method'),
        }
        with patch.object(validation_audit, 'FAULTS', faults):
            self.assertEqual(validation_audit.audit(), {
                'survives': 'missed', 'stale': 'inconclusive', 'missing_test': 'inconclusive'})
