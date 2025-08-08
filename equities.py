
from typing import List
import eval7, random

def mc_equity(hero: List[str], villain_range: List[str], board: List[str], iters: int = 20000) -> float:
    dead = set(hero + board)
    deck = [str(c) for c in eval7.Card.range("xx")]
    deck = [c for c in deck if c not in dead]
    hero_cards = [eval7.Card(c) for c in hero]
    board_cards = [eval7.Card(c) for c in board]
    wins = ties = runs = 0
    for _ in range(iters):
        vc = random.choice(villain_range)
        v1, v2 = vc[:2], vc[2:]
        if v1 in dead or v2 in dead: 
            continue
        vcards = [eval7.Card(v1), eval7.Card(v2)]
        remaining = [c for c in deck if c not in {v1, v2}]
        need = 5 - len(board_cards)
        sampled = random.sample(remaining, need)
        b = board_cards + [eval7.Card(c) for c in sampled]
        hv = eval7.evaluate(b + hero_cards)
        vv = eval7.evaluate(b + vcards)
        runs += 1
        if hv > vv:
            wins += 1
        elif hv == vv:
            ties += 1
    runs = max(1, runs)
    return (wins + 0.5*ties)/runs
