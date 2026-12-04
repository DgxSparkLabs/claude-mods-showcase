def average(values):
    return sum(values) / len(values)


def report(batches):
    return [average(b) for b in batches]
