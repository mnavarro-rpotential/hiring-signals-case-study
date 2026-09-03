import csv
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_peer_group_has_twelve_companies():
    peers = yaml.safe_load((ROOT / "config" / "peers.yaml").read_text())["industrial_automation"]
    assert len(peers) == len(set(peers)) == 12


def test_ai_skill_ids_exist_in_taxonomy():
    tax = ROOT / "landing" / "beacon" / "taxonomy" / "skills_2026.2.csv"
    if not tax.exists():
        pytest.skip("landing not mounted")
    ids = {r["skill_id"] for r in csv.DictReader(tax.open())}
    cfg = yaml.safe_load((ROOT / "config" / "ai_roles.yaml").read_text())
    assert set(cfg["ai_skill_ids"]) <= ids
