import unittest
from src.valuation import (
    capm, wacc, dcf, equity_value, sensitivity_analysis,
)


class TestValuation(unittest.TestCase):
    def test_capm(self):
        self.assertAlmostEqual(capm(0.04, 1.2, 0.10), 0.112)

    def test_wacc(self):
        self.assertAlmostEqual(wacc(600, 400, 0.12, 0.06, 0.25), 0.09)

    def test_all_equity(self):
        self.assertAlmostEqual(wacc(100, 0, 0.10, 0.05, 0.25), 0.10)

    def test_dcf(self):
        result = dcf([100], 0.10, 0.02)
        self.assertAlmostEqual(result["terminal_value"], 1275)
        self.assertAlmostEqual(result["enterprise_value"], 1250)

    def test_equity_value(self):
        self.assertEqual(equity_value(1000, 300, 50), 750)

    def test_sensitivity(self):
        result = sensitivity_analysis([100], [0.10, 0.12], [0.02, 0.10])
        self.assertAlmostEqual(result["enterprise_values"][0][0], 1250)
        self.assertIsNone(result["enterprise_values"][0][1])
        self.assertLess(result["enterprise_values"][1][0], 1250)

    def test_invalid_growth(self):
        with self.assertRaises(ValueError):
            dcf([100], 0.08, 0.08)

    def test_invalid_capital(self):
        with self.assertRaises(ValueError):
            wacc(0, 0, 0.12, 0.06, 0.25)

    def test_empty_forecast(self):
        with self.assertRaises(ValueError):
            dcf([], 0.10, 0.02)

    def test_non_finite_input(self):
        with self.assertRaises(ValueError):
            capm(0.04, float("nan"), 0.10)


if __name__ == "__main__":
    unittest.main()
