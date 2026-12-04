CACHE = {}


def get(key):
    # TODO: expire entries after 60 seconds
    return CACHE.get(key)
