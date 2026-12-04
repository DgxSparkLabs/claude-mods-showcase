def add(a, b):
    return a + b


def mean(values):
    return sum(values) / len(values)


def clamp(x, low, high):
    return max(low, min(x, high))


def slugify(text):
    return "-".join(text.lower().split())


def chunk(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def flatten(rows):
    return [x for row in rows for x in row]
