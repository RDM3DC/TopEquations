# Four-Sample Recovery v2

**Public preprint · Not peer reviewed.**

This note studies the worst-case ambiguity of four bounded-error samples of a repeated exponential with a positive real decay factor. The exact pairwise thresholds are scoped to the spaces and hypotheses in the paper. The universal upper bound follows from Gautschi (1963); no priority claim is made.
Read Four-Sample-Recovery-v2.pdf. manuscript.txt is editable source. The numerical and symbolic replays require Python 3 with NumPy, SciPy and SymPy. ReportLab is only needed to run the optional renderer, which writes a fresh PDF; the published PDF is the review copy. Run python3 verify.py and python3 symbolic.py from this directory. They write pairs.csv and asymptotic.csv respectively. Terminal output from the reported runs is in results.txt and symbolic.txt. The optional render.py uses DejaVu fonts at Linux system paths.

## Review boundary
The result concerns a positive real repeated node, an unknown signed or vector intercept with a norm floor, unrestricted slope, and an absolute error ball at each of four equally spaced readings. It does not establish a physical effect or a superior acquisition algorithm. The sharp factor 32 concerns the cube of the compatible diameter. The radius is half that diameter. This is a research note, not a ranked registry entry.

## Prior-art search notes
Searches combined confluent Prony systems, single repeated pole, sharp constants, four moments, minimax modulus of continuity, critically damped models, generalized spikes, collisions and bounded-error parameter estimation. The polynomial and upper estimate follow from Gautschi (1963). No exact match for the piecewise simultaneous threshold was identified. This is a targeted search, not an exhaustive bibliographic review. A reviewer should also examine classical Chebyshev approximation and optimal recovery for nonlinear families, including set-membership identification. The coefficient 32 can change under different noise normalizations. Comparing theorem hypotheses is more useful than comparing numbers alone.

- https://arxiv.org/abs/1106.1137 — classical recurrence, local accuracy and conditioning.
- https://arxiv.org/abs/1409.3137 — generalized spike recovery.
- https://arxiv.org/abs/2203.11923 — singular values of clustered confluent systems and Fourier observations.
- https://arxiv.org/abs/1904.09186 — related minimax theory for clustered ordinary point sources.
- https://doi.org/10.1137/20M1328476 — broader optimal recovery with observation errors.

## Checks to repeat independently
Verify the inverse formula, especially the sign of the first difference. Test r=3s at the transition. Try to improve the bound using nonparallel intercepts in dimension two. Check whether bounds on slopes or a known initial intercept should be part of a specific application. The original symbolic family proves asymptotic sharpness without using the new exact finite-noise formula.

## Revision 2
Two fresh AI reviews examined the proof and prior work separately. No external human peer review took place. Reproduction of the shipped v1 scripts matched both logs. The revised definition uses infimum rather than assuming attainment in every normed space. The nonattainment example and classical reduction appear on page 6. Run exact.py for independent rational checks of the scaled rows, including the sign transition. Prioritize the simultaneous threshold over the coefficient in any novelty assessment.
https://www.cs.purdue.edu/homes/wxg/selected_works/section_01/019.pdf

## Publication replay

`python verify.py`, `python symbolic.py` and `python exact.py` ran successfully with NumPy 2.3.5, SciPy 1.17.0 and SymPy 1.14.0. The 171 scalar LP comparisons had a maximum full-distance discrepancy of 2.86e-16 or less on this run; the separate exact check covered 190 rational pairs. The CSV files and logs are the original reproduction receipts.

Published PDF SHA-256: `c145090bc3beaaf769b5f7adcaa657a745a3d92a2f0f5a052e191c1a494f3c2b`.
