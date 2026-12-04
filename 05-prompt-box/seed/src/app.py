def load_orders(path):
    # TODO: handle an empty file without crashing
    with open(path) as f:
        return [line.split(",") for line in f]


def total(orders):
    # TODO: skip rows with a missing price
    return sum(float(o[2]) for o in orders)
