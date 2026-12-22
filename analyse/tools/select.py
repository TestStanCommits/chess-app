import json, sys, math, chess
D = sys.argv[1]
wc = lambda cp: 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-2000, min(2000, cp)))) - 1)
rows = [json.loads(l) for l in open(D + "/analysis.jsonl")]
ex = []
for g in rows:
    for m in g["moves"]:
        if m["ply"] < 8: continue
        if m["ply"] >= 44: break
        best = m["best"][0]
        before, after = wc(best["cp"]), wc(m["after_cp"])
        drop = before - after
        if m["played"] == best["san"]: continue
        if before < 35: break  # al verloren: daarna niet meer zoeken
        if drop >= 15:
            ex.append({"url": g["url"], "color": g["color"], "opening": g["opening"], "opp": g["opp"], "me": g["me"],
                       "moves_before": g["sans"][:m["ply"]], "full": g["sans"], **m, "wc_before": round(before), "wc_after": round(after), "drop": round(drop)})
            break
print(len(ex), "partijen met een duidelijke eerste fout na de opening")
for e in ex:
    print(f'{e["opening"][:22]:22} zet {e["ply"]//2+1:>2} {"" if e["color"]=="w" else "..."}{e["played"]:6} beter {e["best"][0]["san"]:6} {e["wc_before"]}%->{e["wc_after"]}%')
json.dump(ex, open(D + "/exercises_raw.json", "w"), indent=1)
