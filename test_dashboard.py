"""Offline Streamlit integration tests; SEC requests are mocked."""
import os
import unittest
from unittest.mock import patch
from test_v1 import fixture

try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipIf(AppTest is None, 'Streamlit is not installed')
class TestDashboard(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'SEC_CONTACT_EMAIL':'tester@example.com'})
        self.env.start(); self.addCleanup(self.env.stop)
        self.mock = patch('src.sec_edgar.get_company_facts', side_effect=lambda ticker,email:fixture(ticker))
        self.mock.start(); self.addCleanup(self.mock.stop)
        import streamlit as st
        st.cache_data.clear()
        self.at=AppTest.from_file('app.py',default_timeout=30).run()
        self.assertFalse(self.at.exception)
    def nav(self,page):
        self.at.sidebar.radio[0].set_value(page).run()
        self.assertFalse(self.at.exception)
    def test_company_research_and_ai(self):
        self.at.button[0].click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any(m.label=='Revenue' for m in self.at.metric))
        self.nav('AI Research')
        self.assertTrue(any('Additional evidence' in c.value for c in self.at.code))
    def test_comparison(self):
        self.nav('Company Comparison')
        self.at.button[0].click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(any('Historical Company Comparison' in h.value for h in self.at.subheader))
    def test_invalid_comparison(self):
        self.nav('Company Comparison')
        self.at.text_input[0].set_value('AAPL,AAPL')
        self.at.button[0].click().run()
        self.assertFalse(self.at.exception)
        self.assertTrue(self.at.error)
    def test_valuation(self):
        self.nav('Valuation Lab')
        self.assertTrue(any(m.label=='WACC' and m.value=='8.52%' for m in self.at.metric))
    def test_about(self):
        self.nav('About')
        self.assertTrue(any(h.value=='About FinAgent Lab' for h in self.at.header))
