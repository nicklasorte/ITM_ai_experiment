"""The stored MATLAB results the parity tests compare against are frozen."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_reference_hashes():
    lines = [l for l in (ROOT / "py/tests/reference_runs_rev1.sha256").read_text().splitlines()
             if l.strip() and not l.startswith("#")]
    assert len(lines) >= 40
    for line in lines:
        want, rel = line.split(None, 1)
        p = ROOT / rel.strip()
        assert p.is_file() and not p.is_symlink(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, f"{rel} changed"
