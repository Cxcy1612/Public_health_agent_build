# task1_PublicHealth/tests/test_cli_smoke.py
from src import cli

def test_cli_importable():
    assert hasattr(cli, "main")
