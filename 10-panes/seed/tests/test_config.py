from config import load


def test_load():
    assert load("config.json")["port"] == 8080
