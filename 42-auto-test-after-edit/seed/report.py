import pricing


def summary(orders):
    return [pricing.total_price(o) for o in orders]
