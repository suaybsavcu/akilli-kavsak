"""requirements.lock, requirements.txt ile ayni surumleri icermeli. Docker imaji lock'tan kurulur."""

import re
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SURUM = re.compile(r"^([A-Za-z0-9._-]+)(?:\[[^\]]*\])?==([^\s;\\]+)", re.MULTILINE)


def _surumler(dosya: str) -> dict[str, str]:
    return dict(SURUM.findall((KOK / dosya).read_text(encoding="utf-8")))


def test_kilit_guncel():
    istenen, kilit = _surumler("requirements.txt"), _surumler("requirements.lock")
    assert istenen, "requirements.txt okunamadi"
    eski = {ad: s for ad, s in istenen.items() if kilit.get(ad) != s}
    assert not eski, f"requirements.lock eski: {eski}. Yenileme komutu: backend/README.md"
