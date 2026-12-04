from config import load


def main():
    cfg = load("config.json")
    print("port", cfg["port"])
