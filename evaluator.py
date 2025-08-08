
from dataclasses import dataclass, field
from typing import List, Dict
from .exploit import adjust_fe, bluff_multiplier

@dataclass
class SpotState:
    pot: float
    hero_stack: float
    vil_stack: float
    street: str  # 'preflop','flop','turn','river'
    board: List[str] = field(default_factory=list)
    hero: List[str] = field(default_factory=list)
    profile: str = "Reg"

def pot_odds_to_call(pot: float, bet: float) -> float:
    return bet / (pot + bet)

def estimate_ev_call(equity: float, pot: float, bet: float) -> float:
    return equity * (pot + bet) - (1 - equity) * bet

def estimate_ev_bet(equity: float, pot: float, bet_size: float, fe: float, cont_equity: float) -> float:
    return fe * pot + (1 - fe) * (cont_equity * (pot + 2*bet_size) - (1 - cont_equity) * bet_size)

def score_actions(state: SpotState, equity_est: float, sizing: float, profile: str) -> Dict[str, float]:
    pot = state.pot
    bet = pot * sizing
    fe_base = 0.35 if state.street!="preflop" else 0.0
    fe = adjust_fe(fe_base, profile)
    # simplistic
    ev_check = equity_est * pot
    ev_bet = estimate_ev_bet(equity_est, pot, bet, fe, cont_equity=max(0.35, equity_est*0.9))
    # slightly penalise pure bluffs vs stations
    bluff_mult = 1.0 if profile!="Calling Station" else 0.8
    ev_bluff = ev_bet * bluff_mult
    return {"check": ev_check, f"bet_{int(sizing*100)}%": ev_bet, "bluff": ev_bluff}
