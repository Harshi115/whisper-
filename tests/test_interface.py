import unittest
from pathlib import Path
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest=None

@unittest.skipIf(AppTest is None,"Streamlit not installed locally")
class InterfaceTests(unittest.TestCase):
    def test_initial_workspace(self):
        app=AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
        self.assertEqual(len(app.exception),0)
        self.assertTrue(any(b.label=="Generate transcript" and b.proto.disabled for b in app.button))
