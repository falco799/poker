
import random
from typing import List

RANKS = "23456789TJQKA"
SUITS = "shdc"  # spade, heart, diamond, club

def make_deck() -> List[str]:
    return [r+s for r in RANKS for s in SUITS]

def remove_cards(deck: List[str], cards: List[str]) -> List[str]:
    s = set(cards)
    return [c for c in deck if c not in s]

def deal_random(deck: List[str], n: int) -> List[str]:
    deck_copy = deck[:]
    random.shuffle(deck_copy)
    return deck_copy[:n]

def to_pretty(card: str) -> str:
    suit_map = {"s":"♠","h":"♥","d":"♦","c":"♣"}
    return card[0] + suit_map[card[1]]
