from config import load_config

assert "port" in load_config(), "config has no port"
print("ok")
