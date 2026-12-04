import sys
from config import load


def run(argv):
    cfg = load(argv[1])
    return cfg
