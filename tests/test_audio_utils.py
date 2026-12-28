import unittest
from pathlib import Path
from unittest.mock import Mock
from audio_utils import transcribe_bytes, sentiment_label


class TestAudioUtils(unittest.TestCase):
    def test_temp_file_removed_after_success(self):
        model = Mock()
        def read_file(path):
            self.assertEqual(Path(path).read_bytes(), b"test")
            self.assertEqual(Path(path).suffix, ".wav")
            return {"text": "hello"}
        model.transcribe.side_effect = read_file
        self.assertEqual(transcribe_bytes(model,b"test","sample.wav"),{"text":"hello"})
        self.assertFalse(Path(model.transcribe.call_args.args[0]).exists())

    def test_temp_file_removed_after_failure(self):
        model = Mock()
        model.transcribe.side_effect = RuntimeError("decode failed")
        with self.assertRaises(RuntimeError):
            transcribe_bytes(model,b"test","sample.ogg")
        self.assertFalse(Path(model.transcribe.call_args.args[0]).exists())

    def test_rejects_invalid_input(self):
        for data,name in [(b"","sample.wav"),(b"test","sample.exe")]:
            with self.assertRaises(ValueError):
                transcribe_bytes(Mock(),data,name)

    def test_sentiment_thresholds(self):
        self.assertEqual([sentiment_label(x) for x in [-.8,-.1,0,.1,.8]],
            ["Highly negative","Slightly negative","Neutral","Slightly positive","Highly positive"])
