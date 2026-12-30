import subprocess
import sys
from pathlib import Path

import pytest

Image = pytest.importorskip("PIL.Image")
SCRIPT = Path(__file__).parents[1] / "skills/apply/scripts/prepare_docs.py"


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def photo(path, size=(3000, 2000)):
    Image.effect_noise(size, 90).convert("RGB").save(path)
    return path


def test_join_two_noisy_sides_fits_the_limit(tmp_path):
    out = tmp_path / "id.pdf"
    r = run("join", photo(tmp_path / "a.jpg"), photo(tmp_path / "b.png"), "--out", out)
    assert r.returncode == 0, r.stderr
    assert out.read_bytes().startswith(b"%PDF") and out.stat().st_size < 2 * 1024 * 1024
    assert run("check", out).returncode == 0


def test_join_does_not_overwrite(tmp_path):
    a = photo(tmp_path / "a.jpg", (300, 200))
    out = tmp_path / "id.pdf"
    out.write_text("keep me")
    assert run("join", a, "--out", out).returncode != 0
    assert out.read_text() == "keep me"


def test_check_finds_problems(tmp_path):
    big = tmp_path / "big.pdf"
    big.write_bytes(b"%PDF" + b"0" * (2 * 1024 * 1024))
    fake = tmp_path / "fake.pdf"
    fake.write_text("hello")
    heic = tmp_path / "x.heic"
    heic.write_text("x")
    r = run("check", big, fake, heic, tmp_path / "none.pdf")
    assert r.returncode == 1
    for text in ("over 2 MB", "not really", "not accepted", "not found"):
        assert text in r.stdout
