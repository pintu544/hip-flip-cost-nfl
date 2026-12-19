"""Hip-Flip Cost feature engine for 10 Hz player tracking.

Trace frame: dict with x, y (yards), s (yd/s), a (yd/s^2),
o (orientation deg, direction body faces), dir (movement direction deg).
Angles follow Kaggle NFL convention (degrees, 0 = +x axis in our synthetic data;
real-data adapter must confirm convention after entry).
Pure stdlib so it runs identically in tests, notebook, and CI.
"""
import math, random, statistics

def wrap_deg(d):
    return (d + 180.0) % 360.0 - 180.0

def alignment(o, direction):
    """1 = facing exactly where moving, -1 = facing opposite."""
    return math.cos(math.radians(wrap_deg(o - direction)))

def misalignment_deg(o, direction):
    return abs(wrap_deg(o - direction))

def detect_cuts(trace, thresh_deg=30.0, min_gap=3):
    """Indices where movement direction changes by > thresh vs 2 frames earlier."""
    cuts, last = [], -10**9
    for i in range(2, len(trace)):
        if abs(wrap_deg(trace[i]["dir"] - trace[i-2]["dir"])) > thresh_deg and i - last >= min_gap:
            cuts.append(i); last = i
    return cuts

def hip_flip_latency(trace, cut_idx, dt=0.1, tol_deg=15.0, max_frames=20):
    """Seconds from cut until body re-aligns to movement within tol. None if never."""
    start = None
    for j in range(cut_idx, min(len(trace), cut_idx + max_frames)):
        m = misalignment_deg(trace[j]["o"], trace[j]["dir"])
        if start is None and m > tol_deg: start = j
        elif start is not None and m <= tol_deg:
            return round((j - start) * dt, 3)
    return 0.0 if start is None else None

def speed_retention(trace, cut_idx, pre=3, post=5):
    lo = max(0, cut_idx - pre); hi = min(len(trace), cut_idx + post + 1)
    speeds = [f["s"] for f in trace[lo:hi]]
    peak = max(speeds) if speeds else 0.0
    return round(min(speeds) / peak, 4) if peak > 0 else 0.0

def exit_burst(trace, cut_idx, frames=3):
    seg = trace[cut_idx:cut_idx + frames]
    return round(statistics.mean([f["a"] for f in seg]), 4) if seg else 0.0

def misalignment_integral(trace, cut_idx, dt=0.1, post=10):
    seg = trace[cut_idx:cut_idx + post]
    return round(sum(misalignment_deg(f["o"], f["dir"]) for f in seg) * dt, 3)

def curvature(trace, i):
    if i <= 0 or i >= len(trace) - 1: return 0.0
    a, b, c = trace[i-1], trace[i], trace[i+1]
    v1 = (b["x"]-a["x"], b["y"]-a["y"]); v2 = (c["x"]-b["x"], c["y"]-b["y"])
    n1 = math.hypot(*v1); n2 = math.hypot(*v2)
    if n1 == 0 or n2 == 0: return 0.0
    cosang = max(-1.0, min(1.0, (v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
    return round(math.acos(cosang) / ((n1+n2)/2), 4)  # rad per yard

def attempt_features(trace, dt=0.1):
    cuts = detect_cuts(trace)
    if not cuts:
        return {"n_cuts": 0, "hip_flip_latency_s": None, "speed_retention": None,
                "exit_burst": None, "misalignment_integral_deg_s": None,
                "mean_alignment": round(statistics.mean([alignment(f["o"], f["dir"]) for f in trace]), 4) if trace else None,
                "peak_speed": round(max([f["s"] for f in trace]), 3) if trace else None}
    lat = [hip_flip_latency(trace, c, dt) for c in cuts]
    lat = [x for x in lat if x is not None]
    return {
        "n_cuts": len(cuts),
        "hip_flip_latency_s": round(statistics.mean(lat), 3) if lat else None,
        "speed_retention": round(statistics.mean([speed_retention(trace, c) for c in cuts]), 4),
        "exit_burst": round(statistics.mean([exit_burst(trace, c) for c in cuts]), 4),
        "misalignment_integral_deg_s": round(statistics.mean([misalignment_integral(trace, c, dt) for c in cuts]), 3),
        "mean_alignment": round(statistics.mean([alignment(f["o"], f["dir"]) for f in trace]), 4),
        "peak_speed": round(max(f["s"] for f in trace), 3),
        "hip_flip_cost": round(statistics.mean([misalignment_integral(trace, c, dt) for c in cuts]) /
                               max(0.01, statistics.mean([speed_retention(trace, c) for c in cuts])), 3),
    }

def icc_1_1(groups):
    """One-way random ICC for repeated attempts: groups = list of lists per player."""
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) < 2: return None
    k = statistics.mean([len(g) for g in groups])
    grand = statistics.mean([x for g in groups for x in g])
    msb = sum(len(g)*(statistics.mean(g)-grand)**2 for g in groups) / (len(groups)-1)
    msw = sum(sum((x-statistics.mean(g))**2 for x in g) for g in groups) / sum(len(g)-1 for g in groups)
    if msb + (k-1)*msw == 0: return 0.0
    return round((msb-msw)/(msb+(k-1)*msw), 4)

def pearson(xs, ys):
    if len(xs) < 3 or len(xs) != len(ys): return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return round(num/den, 4) if den else None

def bootstrap_ci(xs, ys, n=1000, seed=42):
    rng = random.Random(seed); vals = []
    for _ in range(n):
        idx = [rng.randrange(len(xs)) for _ in xs]
        r = pearson([xs[i] for i in idx], [ys[i] for i in idx])
        if r is not None: vals.append(r)
    if not vals: return None
    vals.sort()
    return (round(vals[int(0.025*len(vals))], 4), round(vals[int(0.975*len(vals))-1], 4))

def zscore_by_group(rows, value_key, group_key):
    groups = {}
    for r in rows: groups.setdefault(r[group_key], []).append(r[value_key])
    stats = {g: (statistics.mean(v), statistics.pstdev(v) or 1.0) for g, v in groups.items()}
    return [round((r[value_key]-stats[r[group_key]][0])/stats[r[group_key]][1], 4) for r in rows]

def attempt_features_no_orientation(trace, dt=0.1):
    """Real combine_tracking has x,y,s,a,dis,dir but NO orientation o.
    Direction-change analogues: cut count, dir-change integral in cut
    window, speed retention, exit burst, curvature, and recovery latency
    (time from cut until speed recovers to 90% of pre-cut peak)."""
    if not trace:
        return {"n_cuts":0,"dir_change_integral_deg_s":None,"speed_retention":None,
                "exit_burst":None,"recovery_latency_s":None,"mean_curvature":None,"peak_speed":None}
    cuts = detect_cuts(trace)
    base = {"n_cuts":len(cuts),
            "mean_curvature":round(statistics.mean([curvature(trace,i) for i in range(len(trace))]),4),
            "peak_speed":round(max(f["s"] for f in trace),3)}
    if not cuts:
        return {**base,"dir_change_integral_deg_s":None,"speed_retention":None,
                "exit_burst":None,"recovery_latency_s":None}
    def dci(c):
        seg=trace[c:c+10]
        return sum(abs(wrap_deg(seg[i]["dir"]-seg[i-1]["dir"])) for i in range(1,len(seg)))*dt
    def recovery(c):
        pre=max([f["s"] for f in trace[max(0,c-3):c+1]] or [0])
        if pre<=0: return None
        for j in range(c,min(len(trace),c+30)):
            if trace[j]["s"]>=0.9*pre: return round((j-c)*dt,3)
        return None
    rec=[recovery(c) for c in cuts]; rec=[x for x in rec if x is not None]
    return {**base,
        "dir_change_integral_deg_s":round(statistics.mean([dci(c) for c in cuts]),3),
        "speed_retention":round(statistics.mean([speed_retention(trace,c) for c in cuts]),4),
        "exit_burst":round(statistics.mean([exit_burst(trace,c) for c in cuts]),4),
        "recovery_latency_s":round(statistics.mean(rec),3) if rec else None}
