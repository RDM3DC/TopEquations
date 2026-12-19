# Flagship v0.7 — bounded causal scenario history

Parent main dde7a2759d970d72f251cd6b535edb2822761f99. See PROTOCOL_V07.md. 144 runs, seeds 600–623, six policies. Each graph supplies six known demand/health scenarios, three with single-edge positive derating. The simulator observes one state at each unit epoch, two .5-time steps per epoch, 24 epochs. Even seeds use repeated random six-state cycles; odd seeds use IID uniform state sampling. Topology family also varies by parity, so only within-stratum policy comparisons support conclusions.

The predictor stores at most 12 past observed state transitions and the last state. Conditional probabilities are p(j|i)=(1+N_ij)/(6+sum_j N_ij), where counts are from the bounded history. Marginal control uses destination counts from the identical records. No lookahead into hidden schedule. Current state and next prediction receive equal weight. Optimize .75 times weighted catalog mean power plus .25 times maximum catalog power, with the same finite candidate set and movement tariffs. The active worst scenario gradient is included, averaging near-ties. No v0.6 single-derating monotonic guard is imposed in this alternate scenario policy. The known catalog is a strong assumption. History is a conventional bounded Markov predictor, not a proven novel geometric compression method.

| Policy | Recurring total | IID total | Overall total | Overall mean peak | Recurring Brier |
|---|---:|---:|---:|---:|---:|
| Static | 21.356101 | 17.087879 | 19.221990 | 1.450388 | .833333 |
| v0.5 nominal | 18.760613 | 17.243296 | 18.001954 | 2.497775 | .833333 |
| Uniform robust | 14.887935 | 10.762541 | 12.825238 | 1.064374 | .833333 |
| Frequency robust | 14.903963 | 10.759664 | 12.831813 | 1.066351 | .861455 |
| History robust | 14.850919 | 10.751199 | 12.801059 | 1.064837 | .536836 |
| Ordinary metric history | 14.850919 | 10.751199 | 12.801059 | 1.064837 | .536836 |

Preregistered aggregate criterion passes: recurring Brier -37.68%, recurring total -0.356%, IID total -0.079% vs frequency. Overall total -28.89% vs nominal, -0.24% vs frequency, -0.19% vs uniform robust. Most improvement is robust multi-scenario planning, not history. Worst realized peak 2.056733 for all four robust policies, vs 8.229943 nominal and 4.831066 static. IID prediction Brier .852119 vs uniform .833333; memory does not beat the correct uniform prior on IID. No generalization claim or uncertainty interval. Maximum budget/current/power residuals 3.55e-15/1.93e-14/7.11e-15, floor .15, shape norm .65, cumulative motion <=12, metric control matches within 1.07e-14. 101/101 local regression tests passed, 10 new. No physical memory byte savings or physical energy validation. Still a real-valued connected graph, not complex BZ/Chern simulation. Movement cost is illustrative.

Reproduce with OPENBLAS_NUM_THREADS=1 python anticipatory.py from this folder and python -m unittest discover -v. For full 101-test suite also include the prior audit test and implementation from research/ in the test path. Tested source blobs 892945aca2bd474928bd210af073dd1f2e4af98f and c3ef8d18edea9e28cd7bb4275fd3b0c5eed9ddb3. No rank or gold change.
