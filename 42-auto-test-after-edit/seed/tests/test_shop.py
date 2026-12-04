import unittest

import cart
import pricing
import report


class PricingTest(unittest.TestCase):
    def test_round_money(self):
        self.assertEqual(pricing.round_money(2.345), 2.35)

    def test_with_tax(self):
        self.assertEqual(pricing.with_tax(10), 12.0)


class CallerTest(unittest.TestCase):
    def test_checkout(self):
        self.assertEqual(cart.checkout([(2, 3)]), "Total: 6")

    def test_summary(self):
        self.assertEqual(report.summary([[(1, 1)], [(2, 2)]]), [1, 4])
