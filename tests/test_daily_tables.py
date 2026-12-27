import unittest
from decimal import Decimal
from ledger.daily_tables import declarations


class Tables(unittest.TestCase):
    def test_declarations_only(self):
        events = declarations()
        self.assertEqual(len(events), 30 + 31 + 4 + 31 * 4)
        self.assertEqual(len(set(e.id for e in events)), len(events))
        self.assertTrue(all(e.kind == 'declaration' and e.pay_date > e.record_date for e in events))
        self.assertEqual(sum(e.per_share for e in events if e.ticker=='STRC' and e.record_date.month==12), Decimal('1.00'))
        self.assertEqual([str(e.pay_date) for e in events if e.ticker=='STRC' and str(e.record_date)=='2026-12-31'], ['2027-01-04'])
        self.assertEqual([e.per_share for e in events if e.ticker=='STRE'], [Decimal('2.50')])
