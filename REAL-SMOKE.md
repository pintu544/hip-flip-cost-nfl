# Real-data smoke — 19 Dec 2026 (entered, userHasEntered=true, 1,229 teams)
Downloaded via Kaggle API to /tmp only (combine_tracking 463,189 rows, combine_results, players, player_career_successes); raw data deleted after, never committed. Script: scripts/real_smoke.py · aggregates: real_smoke.json · tests 10/10.

## Critical schema finding
combine_tracking columns: draft_year,event_id,nfl_id,entity_type,time,drill_type,drill_name,attempt,x,y,s,a,dis,dir — **NO orientation `o`**. Original hip-flip (body orientation vs movement) is NOT measurable at the Combine. Adapted to direction-change analogues: cut count, dir-change integral, speed retention, exit burst, recovery latency (to 90% pre-cut peak), curvature, peak speed. 510 players, 6,310 attempts scored, 56 drills, 2023–2025. dir 0–360°.

## Features (attempt level)
n_cuts mean 1.48 · speed_retention 0.244±0.173 (n=3,545 with cuts) · exit_burst 4.26±1.94 · recovery_latency 0.186±0.164s · dir_change_integral 6.58±2.84 deg·s · peak_speed 7.94±1.51 yd/s. No NaN/constant features. Backpedal-transition cuts rarely trigger >30°/2-frame detector (gradual turn) — detector needs drill-specific tuning.

## ICC reliability gate (same player, same drill, ≥2 attempts)
Pooled ICCs are drill-confounded (peak_speed 0.94, exit_burst 0.74, n_cuts 0.68, speed_retention 0.63, curvature 0.57, recovery 0.45, dir-integral 0.30) — do NOT quote as reliability.
Within-drill (honest): three-cone speed_retention 0.49 (38 players), gauntlet recovery 0.45 / dir-integral 0.40 / peak 0.66 (74–137), short-shuttle all ≤0.25 (42). Verdict: only speed_retention (three-cone) + gauntlet features pass a modest ≥0.4 gate; recovery/dir-integral fail in cone/shuttle.

## Outcome smoke (unadjusted, exploratory, 269 players, agility drills)
r vs career snaps: curvature −0.14, exit_burst +0.08, dir-integral +0.07, recovery +0.06, speed_retention +0.05, peak +0.03. Weak/null-ish; confounded by position, draft year (2025 rookies truncated), draft slot. No claim until position+year+draft-residualised model with grouped CV.

## Next
Drill-specific cut detector (backpedal), position/year/draft adjustment, game_tracking orientation check (335MB–1GB files, sample one season), figures, writeup. File by 5 Jan only with owner go; deadline 6 Jan 23:59 UTC. Nothing submitted.
