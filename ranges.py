
from typing import List, Dict
import json

RANKS = "23456789TJQKA"
SUITS = "shdc"

def load_default(path: str) -> Dict:
    with open(path, "r") as f:
        return json.load(f)

def expand_hand(hand: str) -> List[str]:
    combos = []
    if len(hand) == 2 and hand[0]==hand[1]:  # pair like 77
        r = hand[0]
        for i in range(len(SUITS)):
            for j in range(i+1, len(SUITS)):
                combos.append(r+SUITS[i]+r+SUITS[j])
        return combos
    if len(hand)==3:
        r1, r2, t = hand[0], hand[1], hand[2]
        if t == "s":
            for s in SUITS:
                combos.append(r1+s + r2+s)
        elif t == "o":
            for s1 in SUITS:
                for s2 in SUITS:
                    if s1!=s2:
                        combos.append(r1+s1 + r2+s2)
        else:  # any
            for s1 in SUITS:
                for s2 in SUITS:
                    combos.append(r1+s1 + r2+s2)
        return combos
    return [hand]

def parse_range(range_str: str) -> List[str]:
    if range_str.strip()=="any":
        # generate naive "any two" combos (subset for performance)
        combos = []
        for r1 in RANKS:
            for r2 in RANKS:
                if r1==r2:
                    # pocket pair combos
                    for i in range(len(SUITS)):
                        for j in range(i+1, len(SUITS)):
                            combos.append(r1+SUITS[i]+r2+SUITS[j])
                else:
                    combos.append(r1+"s"+r2+"h")  # dummy mix
        return combos
    parts = [p.strip() for p in range_str.split(",")]
    combos = []
    for p in parts:
        if p.endswith("+") and len(p)==3 and p[0]==p[1]:  # pocket pair like 77+
            start = RANKS.index(p[0])
            for i in range(start, len(RANKS)):
                r = RANKS[i]
                for i1 in range(len(SUITS)):
                    for i2 in range(i1+1, len(SUITS)):
                        combos.append(r+SUITS[i1]+r+SUITS[i2])
        elif p.endswith("+") and len(p)==4: # e.g., A9s+
            r1, r2, t, _ = p[0], p[1], p[2], p[3]
            idx = RANKS.index(r2)
            for j in range(idx, len(RANKS)):
                rr2 = RANKS[j]
                combos += expand_hand(r1+rr2+t)
        else:
            combos += expand_hand(p)
    return list(dict.fromkeys(combos))

def sample_from_range(range_str: str, exclude: List[str]) -> str:
    import random
    if range_str.strip()=="any":
        deck = [r+s for r in RANKS for s in SUITS]
        left = [c for c in deck if c not in exclude]
        c = random.sample(left, 2)
        return "".join(c)
    combos = parse_range(range_str)
    good = []
    for combo in combos:
        c1, c2 = combo[:2], combo[2:]
        if c1 not in exclude and c2 not in exclude:
            good.append(combo)
    return random.choice(good) if good else None
