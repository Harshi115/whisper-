import unittest
from pathlib import Path
from types import SimpleNamespace
from audio_utils import (temporary_audio, transcribe_audio, subtitle_text, format_timestamp, MAX_BYTES)

class FakeModel:
    def __init__(self, fail=False): self.fail=fail
    def transcribe(self,path,**kwargs):
        self.path=Path(path)
        assert self.path.exists()
        self.kwargs=kwargs
        def gen():
            assert self.path.exists()
            if self.fail: raise RuntimeError("decode failed")
            yield SimpleNamespace(start=0.0,end=1.234,text=" Hello ")
            yield SimpleNamespace(start=1.234,end=4.0,text="world")
        return gen(),SimpleNamespace(language="hi")

class TestStudio(unittest.TestCase):
    def test_lazy_model_results_consumed_before_cleanup(self):
        model=FakeModel()
        seen=[]
        result=transcribe_audio(model,b"audio","clip.wav","hi",True,seen.append,lambda path:4)
        self.assertEqual(result["transcript"],"Hello world")
        self.assertEqual(result["output_language"],"en")
        self.assertEqual(model.kwargs["task"],"translate")
        self.assertEqual(seen[-1],1.0)
        self.assertFalse(model.path.exists())

    def test_temp_cleanup_on_lazy_failure(self):
        model=FakeModel(True)
        with self.assertRaises(RuntimeError): transcribe_audio(model,b"audio","clip.wav",duration_reader=lambda path:4)
        self.assertFalse(model.path.exists())

    def test_rejects_large_or_invalid_files(self):
        for data,name in [(b"","clip.wav"),(b"x","clip.exe"),(b"x"*(MAX_BYTES+1),"clip.mp3")]:
            with self.assertRaises(ValueError):
                with temporary_audio(data,name): pass

    def test_subtitle_formats(self):
        segments=[{"start":0,"end":1.234,"text":"Hello"}]
        self.assertEqual(subtitle_text(segments),"1\n00:00:00,000 --> 00:00:01,234\nHello\n")
        self.assertEqual(subtitle_text(segments,True),"WEBVTT\n\n00:00:00.000 --> 00:00:01.234\nHello\n")
        self.assertEqual(format_timestamp(3661.001),"01:01:01.001")
