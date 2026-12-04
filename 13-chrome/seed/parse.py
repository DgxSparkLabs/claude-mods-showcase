# TODO: keep quotes inside values
def parse(line):
    """Split 'key=value;key=value' into a dict."""
    result = {}
    for part in line.split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            result[key.strip()] = value.strip()
    return result
# TODO: report bad parts instead of skipping them
