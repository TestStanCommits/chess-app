import json, sys, chess, chess.engine
D = sys.argv[1]
ex = json.load(open(D + "/exercises_raw.json"))
sel = [e for e in ex if e["drop"] >= 18 and e["ply"] <= 40 and e["wc_before"] <= 95 and not e["played"].startswith("O-O")]
eng = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish"); eng.configure({"Threads": 4, "Hash": 512})
V = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}
def mat(b, c): return sum(V[p.piece_type] * (1 if p.color == c else -1) for p in b.piece_map().values())
out = []
for i, e in enumerate(sel):
    b = chess.Board(e["fen"]); me = b.turn
    best = eng.analyse(b, chess.engine.Limit(depth=20), multipv=2)
    a = b.copy(); a.push_san(e["played"])
    ref = eng.analyse(a, chess.engine.Limit(depth=20))
    e["best20"] = [{"san": b.san(x["pv"][0]), "cp": x["score"].pov(me).score(mate_score=10000), "pv": b.variation_san(x["pv"][:12]), "uci": [m.uci() for m in x["pv"][:12]]} for x in best]
    e["ref20"] = {"cp": ref["score"].pov(me).score(mate_score=10000), "pv": a.variation_san(ref["pv"][:12]), "uci": [m.uci() for m in ref["pv"][:12]]}
    # materiaal na 6 plies
    def matafter(start, ucis, n):
        bb = start.copy()
        for u in ucis[:n]: bb.push_uci(u)
        return mat(bb, me) - mat(start, me)
    e["mat_best"] = matafter(b, e["best20"][0]["uci"], 8)
    e["mat_played"] = matafter(a, ref["pv"] and [m.uci() for m in ref["pv"]], 7) + (mat(a, me) - mat(b, me))
    out.append(e)
    n = len(e["moves_before"])
    mv = " ".join((f"{k//2+1}." if k % 2 == 0 else "") + s for k, s in enumerate(e["moves_before"]))
    print(f"\n#{i} {e['opening']} | {'wit' if e['color']=='w' else 'zwart'} | {e['url']}")
    print("  ", mv)
    print("  gespeeld:", e["played"], "eval na:", e["ref20"]["cp"], "| weerlegging:", e["ref20"]["pv"], "| mat:", e["mat_played"])
    for x in e["best20"]: print("  beste:", x["san"], x["cp"], "|", x["pv"])
    print("  mat best na 8:", e["mat_best"])
json.dump(out, open(D + "/exercises_deep.json", "w"))
eng.quit()
