import pricing


def checkout(items):
    return f"Total: {pricing.total_price(items)}"
