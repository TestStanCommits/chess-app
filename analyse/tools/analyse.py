import json, sys, chess, chess.engine
D = sys.argv[1]
X = json.load(open(D + "/classified.json"))
QG_DECLINED = lambda x: x["color"] == "w" and x["sans"][:3] == ["d4", "d5", "c4"] and len(x["sans"]) > 3 and x["sans"][3] != "dxc4"
target = [x for x in X if x["outcome"] == "loss" and (QG_DECLINED(x) or x["opening"] in ("Caro-Kann", "Konings-Indisch"))]
print("te analyseren:", len(target), flush=True)
eng = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
eng.configure({"Threads": 4, "Hash": 256})
def sc(info, pov):
    s = info["score"].pov(pov)
    return {"cp": s.score(mate_score=10000), "mate": s.mate()}
out = open(D + "/analysis.jsonl", "w")
for n, x in enumerate(target):
    b = chess.Board()
    me = chess.WHITE if x["color"] == "w" else chess.BLACK
    moves = []
    for ply, san in enumerate(x["sans"]):
        if ply >= 70: break
        mv = b.parse_san(san)
        if b.turn == me:
            infos = eng.analyse(b, chess.engine.Limit(depth=16), multipv=3)
            fen = b.fen()
            after = b.copy(); after.push(mv)
            if after.is_game_over():
                ainfo = None
                acp = 10000 if after.is_checkmate() else 0
            else:
                ainfo = eng.analyse(after, chess.engine.Limit(depth=16))
                acp = ainfo["score"].pov(me).score(mate_score=10000)
            moves.append({"ply": ply, "fen": fen, "played": san,
                "best": [{"san": b.san(i["pv"][0]), **sc(i, me), "pv": b.variation_san(i["pv"][:10])} for i in infos],
                "after_cp": acp, "reply_pv": (after.variation_san(ainfo["pv"][:10]) if ainfo and "pv" in ainfo else "")})
        b.push(mv)
    x2 = dict(x); x2["moves"] = moves
    out.write(json.dumps(x2) + "\n"); out.flush()
    print(n + 1, x["opening"], x["url"], flush=True)
eng.quit()
print("KLAAR", flush=True)
