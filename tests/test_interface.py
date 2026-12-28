import unittest
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest=None

@unittest.skipIf(AppTest is None,"Streamlit not installed locally")
class InterfaceTests(unittest.TestCase):
    def test_initial_workspace(self):
        app=AppTest.from_file("app.py",default_timeout=30).run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any(b.label=="Generate transcript" and b.disabled for b in app.button))
