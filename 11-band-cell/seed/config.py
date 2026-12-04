import os

def load_config(path="app.cfg"):
    """Read key=value lines into a dict."""
    config = {}
    if os.path.exists(path):
        for line in open(path):
            if "=" in line:
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()
    return config
