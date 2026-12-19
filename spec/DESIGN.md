# DESIGN
src/features.py — angle wrap, alignment, cut detection, hip-flip latency, speed retention, burst, curvature, ICC/split-half, z-score by group, Pearson + bootstrap CI (seeded).
src/synthetic.py — seeded synthetic 10Hz cut traces (labelled synthetic; parameters = alignment skill, entry speed, cut angle).
web/index.html — single-file explorer: canvas trace + alignment curve, sliders (skill/speed/cut angle), live feature readouts from same formulas in JS, synthetic banner, judging-criteria map, gates.
notebook/hip_flip_cost.ipynb — scaffold: load competition CSVs (paths TODO after entry), run feature engine, reliability gate, outcome model, figures (≤9).
tests/test_features.py — stdlib unittest.
Deploy: static web/ to personal Vercel after owner check. Demo: narrated screen-capture style video from slides + TTS if key available, captions burned + .srt.
