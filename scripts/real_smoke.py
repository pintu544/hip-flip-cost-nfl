"""Real-data smoke: combine_tracking.csv (downloaded via Kaggle API to /tmp, never committed).
Usage: python3 scripts/real_smoke.py /tmp/nfl/nfl-big-data-bowl-2027
Aggregate results only -> REAL-SMOKE.md / real_smoke.json in repo root.
"""
import csv, json, os, statistics, sys, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from features import attempt_features_no_orientation, icc_1_1, pearson

base = sys.argv[1]
attempts = collections.defaultdict(list)
meta = {}
rows = 0
with open(os.path.join(base, "combine_tracking.csv")) as f:
    for r in csv.DictReader(f):
        rows += 1
        if r["entity_type"] != "PLAYER":
            continue
        key = (r["nfl_id"], r["drill_name"], r["attempt"], r["event_id"])
        attempts[key].append({"x": float(r["x"]), "y": float(r["y"]), "s": float(r["s"]),
                              "a": float(r["a"]), "dir": float(r["dir"]), "t": r["time"]})
        meta[key] = (r["nfl_id"], r["drill_name"], r["draft_year"])

feats = []
for key, tr in attempts.items():
    tr.sort(key=lambda z: z["t"])
    if len(tr) < 10:
        continue
    f = attempt_features_no_orientation(tr)
    f["nfl_id"], f["drill"], f["year"] = meta[key]
    f["frames"] = len(tr)
    feats.append(f)

FEATS = ["n_cuts", "dir_change_integral_deg_s", "speed_retention", "exit_burst",
         "recovery_latency_s", "mean_curvature", "peak_speed"]
summary = {}
for k in FEATS:
    vals = [f[k] for f in feats if f[k] is not None]
    summary[k] = {"n": len(vals), "mean": round(statistics.mean(vals), 4),
                  "sd": round(statistics.pstdev(vals), 4),
                  "min": round(min(vals), 4), "max": round(max(vals), 4)}

# ICC across repeated attempts of same drill by same player
icc = {}
for k in FEATS:
    groups = collections.defaultdict(list)
    for f in feats:
        if f[k] is not None:
            groups[(f["nfl_id"], f["drill"])].append(f[k])
    g = [v for v in groups.values() if len(v) >= 2]
    icc[k] = {"icc": icc_1_1(g), "groups": len(g),
              "attempts_in_groups": sum(len(x) for x in g)}

icc_by_drill = {}
for drill in ["THREE_CONE_DRILL", "SHORT_SHUTTLE", "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION", "GAUNTLET_DRILL"]:
    sub = [f for f in feats if f["drill"] == drill]
    icc_by_drill[drill] = {}
    for k in ["speed_retention", "recovery_latency_s", "dir_change_integral_deg_s", "peak_speed"]:
        groups = collections.defaultdict(list)
        for f in sub:
            if f[k] is not None:
                groups[f["nfl_id"]].append(f[k])
        g = [v for v in groups.values() if len(v) >= 2]
        icc_by_drill[drill][k] = {"icc": icc_1_1(g), "groups": len(g)}

# Player-level outcome smoke (unadjusted, exploratory only)
players = {}
with open(os.path.join(base, "players.csv")) as f:
    for r in csv.DictReader(f):
        players[r["nfl_id"]] = r
career = {}
with open(os.path.join(base, "player_career_successes.csv")) as f:
    for r in csv.DictReader(f):
        career[r["nfl_id"]] = r
by_player = collections.defaultdict(list)
for f in feats:
    if f["drill"] in ("THREE_CONE_DRILL", "SHORT_SHUTTLE", "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION",
                      "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE", "BOX_DRILL", "W_DRILL"):
        by_player[f["nfl_id"]].append(f)
outcome = {}
for k in FEATS:
    xs, ys, ds = [], [], []
    for pid, fs in by_player.items():
        vals = [f[k] for f in fs if f[k] is not None]
        if not vals or pid not in career or pid not in players:
            continue
        try:
            snaps = sum(int(float(career[pid][c] or 0)) for c in
                        ["career_offensive_snaps", "career_defensive_snaps", "career_special_teams_snaps"])
            pick = float(players[pid]["draft_overall_pick"])
        except (ValueError, TypeError):
            continue
        xs.append(statistics.mean(vals)); ys.append(snaps); ds.append(pick)
    outcome[k] = {"n_players": len(xs), "r_vs_career_snaps": pearson(xs, ys),
                  "r_vs_draft_pick": pearson(xs, ds)}

result = {"rows_total": rows, "attempts_scored": len(feats),
          "players": len({f["nfl_id"] for f in feats}),
          "schema": "combine_tracking: draft_year,event_id,nfl_id,entity_type,time,drill_type,drill_name,attempt,x,y,s,a,dis,dir — NO orientation o",
          "feature_summary": summary, "icc_same_player_same_drill": icc,
          "icc_by_drill": icc_by_drill, "outcome_smoke_unadjusted": outcome}
root = os.path.join(os.path.dirname(__file__), "..")
with open(os.path.join(root, "real_smoke.json"), "w") as f:
    json.dump(result, f, indent=1)
print(json.dumps(result, indent=1))
