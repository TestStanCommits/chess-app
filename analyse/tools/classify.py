import json, io, sys, chess.pgn
from collections import Counter, defaultdict
D = sys.argv[1]
games = json.load(open(D + "/recent_700.json"))
out = []
for g in games:
    pg = chess.pgn.read_game(io.StringIO(g["pgn"]))
    color = "w" if g["white"]["username"].lower() == "stanb010" else "b"
    me = g["white"] if color == "w" else g["black"]
    opp = g["black"] if color == "w" else g["white"]
    res = me["result"]
    outcome = "win" if res == "win" else ("draw" if res in ("agreed","repetition","stalemate","insufficient","timevsinsufficient","50move") else "loss")
    sans = []
    b = pg.board()
    for mv in pg.mainline_moves():
        sans.append(b.san(mv)); b.push(mv)
    s = sans
    op = "overig"
    if color == "w":
        if s[:1] == ["d4"]:
            if len(s) > 2 and s[2] == "c4":
                r = s[1]
                op = {"d5": "Damegambiet", "Nf6": "d4 Pf6 c4", "c5": "d4 c5 c4"}.get(r, "d4 ... c4")
                if r == "d5" and len(s) > 3:
                    op = {"dxc4": "Damegambiet aangenomen", "e6": "Damegambiet geweigerd (e6)", "c6": "Slavisch (c6)",
                          "Nc6": "Tsjigorin (Pc6)", "e5": "Albin-tegengambiet (e5)", "Nf6": "Damegambiet (Pf6)", "Bf5": "Baltisch (Lf5)"}.get(s[3], "Damegambiet: " + s[3])
            else:
                op = "d4 zonder c4 (" + " ".join(s[1:3]) + ")"
        else:
            op = "wit: " + s[0]
    else:
        if s[:1] == ["e4"]:
            op = "Caro-Kann" if len(s) > 1 and s[1] == "c6" else "e4 " + (s[1] if len(s) > 1 else "")
        elif s[:1] == ["d4"]:
            mine = s[1::2][:4]
            op = "Konings-Indisch" if len(s) > 1 and s[1] == "Nf6" and "g6" in mine else "d4 " + " ".join(s[1:2])
        else:
            op = "zwart tegen " + s[0]
    out.append({"url": g["url"], "color": color, "outcome": outcome, "result": res, "opening": op, "eco": g.get("eco", "").split("/")[-1],
                "me": me["rating"], "opp": opp["rating"], "opp_name": opp["username"], "sans": sans, "end_time": g["end_time"], "tc": g["time_control"]})
json.dump(out, open(D + "/classified.json", "w"))
c = defaultdict(Counter)
for x in out: c[(x["color"], x["opening"])][x["outcome"]] += 1
for k, v in sorted(c.items(), key=lambda kv: -sum(kv[1].values())):
    print(k, dict(v))
