# Hip-Flip Cost — NFL Big Data Bowl 2027 explorer

**Live demo:** https://hip-flip-cost-nfl.vercel.app
Orientation–velocity alignment ("hip-flip cost") feature engine + synthetic-labelled interactive explorer for the NFL Big Data Bowl 2027 Open Track. No competition data is used in this repo; the notebook scaffold runs on real data only after the entrant joins/accepts Kaggle rules.
- `src/features.py` pure-stdlib feature engine · `src/synthetic.py` labelled synthetic traces
- `web/index.html` single-file explorer · `notebook/hip_flip_cost.ipynb` Kaggle scaffold
- Tests: `python3 -m unittest discover -s tests`
