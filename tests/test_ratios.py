import unittest

from src.ratios import (
    gross_margin,
    operating_margin,
    net_margin,
    current_ratio,
    debt_to_equity,
)


class TestFinancialRatios(unittest.TestCase):
    def test_gross_margin(self):
        self.assertAlmostEqual(gross_margin(1000, 600), 40)

    def test_operating_margin(self):
        self.assertAlmostEqual(operating_margin(200, 1000), 20)

    def test_net_margin(self):
        self.assertAlmostEqual(net_margin(150, 1000), 15)

    def test_current_ratio(self):
        self.assertAlmostEqual(current_ratio(500, 250), 2)

    def test_debt_to_equity(self):
        self.assertAlmostEqual(debt_to_equity(300, 600), 0.5)

    def test_negative_profit(self):
        self.assertAlmostEqual(net_margin(-100, 1000), -10)

    def test_invalid_denominators(self):
        with self.assertRaises(ValueError):
            current_ratio(500, 0)
        with self.assertRaises(ValueError):
            debt_to_equity(300, -600)

    def test_non_finite_inputs(self):
        with self.assertRaises(ValueError):
            net_margin(float("nan"), 1000)


if __name__ == "__main__":
    unittest.main()
