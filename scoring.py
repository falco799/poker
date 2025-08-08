
def normalise_to_100(values):
    if not values:
        return {}
    best = max(values.values())
    if best == 0:
        return {k: 0 for k in values}
    return {k: int(round(100 * (v / best))) for k, v in values.items()}
