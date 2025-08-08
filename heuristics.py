
def texture_baseline_cbet(board: str) -> float:
    ranks = [board[i] for i in range(0, len(board), 2)]
    suits = [board[i+1] for i in range(0, len(board), 2)]
    uniq_suits = len(set(suits))
    high_card = any(r in "AKQ" for r in ranks)
    # poor-man connectivity
    order = "AKQJT98765432"
    idx = [order.index(r) if r in order else 12 for r in ranks]
    idx.sort()
    connected = len(idx)>=2 and (idx[0]-idx[-1])<=3
    if high_card and uniq_suits==3 and not connected:
        return 0.7
    if uniq_suits==1:
        return 0.35
    if connected:
        return 0.45
    return 0.55

def sizing_hint(has_advantage: bool, polarised: bool) -> float:
    if polarised and has_advantage:
        return 0.75
    if has_advantage:
        return 0.33
    return 0.5
