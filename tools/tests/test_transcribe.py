"""The transcript line format matches the old transcripts: "[hh:mm:ss] text"."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'transcribe'))
from transcribe import line, stamp


def test_stamp():
    assert stamp(0) == '00:00:00'
    assert stamp(1344.6) == '00:22:24'
    assert stamp(3725) == '01:02:05'


def test_line_strips_spaces():
    assert line(1344.6, ' Просто тут стоїть питання ') == '[00:22:24] Просто тут стоїть питання'
