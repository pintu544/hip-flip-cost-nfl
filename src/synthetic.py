"""SYNTHETIC trace generator — illustrative only, never competition data."""
import math, random

def synthetic_cut_trace(skill=0.7, entry_speed=7.0, cut_angle=60.0, frames=40, seed=7):
    """10 Hz trace: run +x, cut by cut_angle at frame 15, body orientation
    re-aligns with lag inversely related to skill (0..1)."""
    rng = random.Random(seed)
    x = y = 0.0; trace = []
    lag = max(1.0, 8.0 * (1.0 - skill))  # frames to re-align
    for i in range(frames):
        direction = 0.0 if i < 15 else cut_angle * min(1.0, (i-14)/3.0)
        # orientation chases direction with lag
        prev_o = trace[-1]["o"] if trace else 0.0
        alpha = 1.0 - math.exp(-1.0/lag)
        orient = prev_o + alpha * (direction - prev_o)
        # speed dips at cut, dip shallower with skill
        dip = (1 - 0.45*(1-skill)) if 15 <= i <= 18 else 1.0
        speed = entry_speed * dip + rng.uniform(-0.05, 0.05)
        accel = (speed - trace[-1]["s"])/0.1 if trace else 0.0
        x += speed*0.1*math.cos(math.radians(direction))
        y += speed*0.1*math.sin(math.radians(direction))
        trace.append({"x": round(x,3), "y": round(y,3), "s": round(speed,3),
                      "a": round(accel,3), "o": round(orient,2), "dir": round(direction,2)})
    return trace
