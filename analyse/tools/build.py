import json, sys, math, chess
sys.path.insert(0, sys.argv[1] + "/tools")
from texts import T
D = sys.argv[1] + "/games"
ex = json.load(open(D + "/exercises_deep.json"))
X = json.load(open(D + "/classified.json"))
NL = str.maketrans({"N": "P", "B": "L", "R": "T", "Q": "D"})
nl = lambda s: s.translate(NL)
wc = lambda cp: round(50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-2000, min(2000, cp)))) - 1))
def seq(fen, sans):
    b = chess.Board(fen); out = []
    for s in sans:
        m = b.parse_san(s); san = b.san(m); b.push(m)
        out.append({"san": nl(san), "uci": m.uci(), "fen": b.fen()})
    return out
items = []
for i, t in T.items():
    e = ex[i]
    b = chess.Board(e["fen"])
    start = chess.Board(); prev = []
    for s in e["moves_before"]: prev.append(start.san(start.parse_san(s))); start.push_san(s)
    assert start.fen() == e["fen"]
    best = e["best20"]
    acc = [best[0]["uci"][0]]
    if len(best) > 1 and best[0]["cp"] - best[1]["cp"] <= 40 and best[1]["san"] != e["played"]: acc.append(best[1]["uci"][0])
    played = b.parse_san(e["played"])
    bestline = seq(e["fen"], [x for x in best[0]["pv"].replace("...", ". ").split() if not x[0].isdigit()])
    a = b.copy(); a.push(played)
    refl = [x for x in e["ref20"]["pv"].replace("...", ". ").split() if not x[0].isdigit()]
    refline = [{"san": nl(e["played"]), "uci": played.uci(), "fen": a.fen()}] + seq(a.fen(), refl)
    last = start.move_stack[-1].uci() if start.move_stack else None
    items.append(dict(id=i, url=e["url"], color=e["color"], opp=e["opp"], me=e["me"], **t,
        fen=e["fen"], ply=e["ply"], moveno=e["ply"] // 2 + 1, prev=[nl(s) for s in prev], last=last,
        legal=[m.uci() for m in b.legal_moves], accept=acc,
        played=nl(e["played"]), playedUci=played.uci(), best=nl(best[0]["san"]),
        wcBefore=wc(best[0]["cp"]), wcAfter=wc(e["ref20"]["cp"]), bestLine=bestline, refLine=refline))
order = {"qg": 0, "ck": 1, "kid": 2}
items.sort(key=lambda x: (order[x["group"]], x["sub"], x["moveno"]))
# stats
def grp(x):
    if x["color"] == "w" and x["sans"][:3] == ["d4", "d5", "c4"]:
        return "Damegambiet aangenomen" if len(x["sans"]) > 3 and x["sans"][3] == "dxc4" else "Damegambiet geweigerd"
    if x["color"] == "w" and x["sans"][:1] == ["d4"]: return "1.d4, zwart speelt geen 1...d5"
    return {"Caro-Kann": "Caro-Kann", "Konings-Indisch": "Konings-Indisch"}.get(x["opening"], "Overig")
st = {}
for x in X:
    k = grp(x); st.setdefault(k, {"win": 0, "draw": 0, "loss": 0}); st[k][x["outcome"]] += 1
stats = dict(total=len(X), win=sum(x["outcome"] == "win" for x in X), loss=sum(x["outcome"] == "loss" for x in X),
    draw=sum(x["outcome"] == "draw" for x in X), analysed=66, since="21 november 2026", rating_now=958,
    byOpening=[dict(name=k, **v) for k, v in sorted(st.items(), key=lambda kv: -sum(kv[1].values()))],
    cats={c: sum(1 for t in T.values() if t["cat"] == c) for c in "ABCD"})
json.dump(dict(stats=stats, items=items), open(sys.argv[1] + "/site/data.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(items), "oefeningen;", stats["cats"])
