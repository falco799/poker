
import streamlit as st
import json, os, random
from core.deck import make_deck, remove_cards, deal_random, to_pretty
from core.ranges import parse_range, sample_from_range
from core.evaluator import SpotState, score_actions
from core.heuristics import texture_baseline_cbet
from core.equities import mc_equity
from core.scoring import normalise_to_100
from tinydb import TinyDB

st.set_page_config(page_title="Poker Spot Trainer", layout="wide")

@st.cache_resource
def get_db():
    os.makedirs("storage", exist_ok=True)
    return TinyDB("storage/tracker.json")
db = get_db()

st.sidebar.title("Poker Spot Trainer — MVP")
mode = st.sidebar.selectbox("Tryb oceny", ["GTO-lite","Exploit"])
profile = st.sidebar.selectbox("Profil przeciwnika", ["Reg","Nit","LAG","Calling Station","Maniak"])
players = st.sidebar.slider("Liczba graczy", 2, 6, 6)
hero_pos = st.sidebar.selectbox("Pozycja Hero", ["UTG","HJ","CO","BTN","SB","BB"], index=3)
stack_bb = st.sidebar.slider("Efektywny stack (bb)", 50, 1000, 200, step=25)
start_street = st.sidebar.selectbox("Start street", ["preflop","flop","turn","river"])
seed = st.sidebar.number_input("Seed", value=0, step=1)

if seed:
    random.seed(seed)

# minimal default ranges inline (for demo)
default_ranges = {
    "CO": "55+,A5s+,K9s+,Q9s+,J9s+,T9s,98s,87s,A9o+,KQo",
    "BTN": "22+,A2s+,K7s+,Q8s+,J8s+,T8s+,98s,87s,76s,A2o+,K9o+,QTo+,JTo"
}

st.header("🎯 Generator spotu")

if st.button("Wygeneruj nowy spot"):
    deck = make_deck()
    hero = deal_random(deck, 2)
    deck = remove_cards(deck, hero)
    board = []
    need = {"preflop":0,"flop":3,"turn":4,"river":5}[start_street]
    if need>0:
        board = deal_random(deck, need)
        deck = remove_cards(deck, board)
    vrange_str = default_ranges.get("BTN" if hero_pos!="BTN" else "CO","22+,A2s+,A2o+")
    villain_range = parse_range(vrange_str)[:800]
    st.session_state["state"] = {"hero": hero, "board": board, "pot": 3.0, "stack": float(stack_bb), "villain_range": villain_range}

state = st.session_state.get("state")
if state:
    hero = state["hero"]; board = state["board"]
    st.subheader("🃏 Twój układ")
    st.write("Hero:", " ".join([to_pretty(c) for c in hero]))
    st.write("Board:", " ".join([to_pretty(c) for c in board]) if board else "—")
    pot = st.number_input("Aktualna pula (BB)", value=float(state.get("pot",3.0)), step=0.5)
    sizing = st.slider("Sugerowany sizing (%)", 20, 150, 50, step=5) / 100.0

    if len(board)>=3:
        btxt = "".join(board[:3])
        base_cbet = texture_baseline_cbet(btxt)
        st.caption(f"Baseline c-bet (heurystyka): {base_cbet:.0%}")

    with st.spinner("Liczenie equity (Monte Carlo)…"):
        eq = mc_equity(hero, state["villain_range"], board, iters=12000)
    st.metric("Equity vs range", f"{eq:.1%}")

    spot = SpotState(pot=pot, hero_stack=state["stack"], vil_stack=state["stack"], street=start_street, board=board, hero=hero, profile=profile)
    scores = score_actions(spot, equity_est=eq, sizing=sizing, profile=profile)
    scores100 = normalise_to_100(scores)

    st.subheader("Ocena akcji")
    st.write({k: f"{v:.2f}" for k,v in scores.items()})
    st.write("Punktacja 0–100:", scores100)

    choice = st.radio("Wybierz akcję", list(scores.keys()))
    if st.button("Zatwierdź akcję"):
        db.insert({
            "hero": hero, "board": board, "equity": eq, "pot": pot, "sizing": sizing, "profile": profile, "choice": choice, "scores": scores
        })
        st.success("Zapisano decyzję. Kliknij 'Wygeneruj nowy spot' aby kontynuować.")
else:
    st.info("Kliknij **Wygeneruj nowy spot** po lewej, aby zacząć.")
