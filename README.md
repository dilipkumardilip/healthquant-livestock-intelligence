# HealthQuant Livestock Intelligence System

[Open the interactive BHB report](https://dilipkumardilip.github.io/healthquant-livestock-intelligence/)

The report illustrates how five milk sensor readings per cow can produce one estimated blood beta-hydroxybutyrate (BHB) concentration. Move the current slider to explore the model.

**Synthetic data only.** The 25 cow records were generated and tuned to produce one false positive in each group. The 15 training cows and 10 test cows illustrate the workflow. The scores are not independent validation. The assumed −0.04 V setting and current response require calibration in milk.

- [Excel workbook](BHB%20Simulation.xlsx) with individual readings, predictions and model assumptions
- [Python algorithm](BHB%20Algorithm.py) with embedded synthetic data
- Current vs. blood BHB graph in [PNG](Current%20vs%20Blood%20BHB.png) and [SVG](Current%20vs%20Blood%20BHB.svg)

Open index.html in a browser or run the following with Python 3.9 or newer to reproduce the analysis.

```sh
python3 "BHB Algorithm.py"
```
