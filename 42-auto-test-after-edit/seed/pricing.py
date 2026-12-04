def total_price(items):
    return sum(price * qty for price, qty in items)


def round_money(x):
    return round(x, 2)


def with_tax(x, rate=0.2):
    return round_money(x * (1 + rate))
