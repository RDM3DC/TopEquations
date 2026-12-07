# Flagship v0.5 — exact marginal-benefit allocation

Parent PR #53 a640e1422cb6dbddf9ae984c02f1994671b0faf3. See MARGINAL_V05_PROTOCOL.md for pre-run experiment design. Same 9-node 16-edge graph, fixed current sources, 24 new seeds 400–423; T=16, dt=.1, capacity budget 16, floor .15, log-shape norm bound .65, shared motion rate .5. Geometry is a spatially uniform SPD material metric g=exp(2X), tr X=0, not optical Jacobi data. Adaptation tariffs .05 per capacity-transfer unit and .20 per log-shape unit are illustrative, not physical work.

For fixed health, source and geometry, K_e=c_e health_e/L_e. Kirchhoff minimization gives P=s^T V=sum I_e^2/K_e and dP/dc_e=-P_e/c_e. With L_e^2=v_e^T exp(2X)v_e, the exact directional derivative is sum_e P_e v_e^T Dexp(2X)[2H] v_e/(2L_e^2). Evaluate Frechet derivatives on an orthonormal trace-free symmetric basis. Test against central differences; no novel tensor theorem is claimed.

Choose the best of no move, capacity-only, geometry-only or half-and-half moves with fractions 1,.5,.25 of the shared motion cap (only allowed modes for ablations). Move capacity from the feasible donor with smallest marginal benefit to the largest marginal beneficiary; project log-shape descent onto the norm ball. Accept only if instantaneous power decrease exceeds declared movement tariffs over a unit-time proxy. This is finite candidate descent, not a global or future-aware optimum. The convex constraints and nonexpansive shape projection preserve budget, floor, shape bound and joint motion cap in exact arithmetic.

| Policy | Mean power | Damage mean | Mean damage peak | Worst peak | Total cost |
|---|---:|---:|---:|---:|---:|
| Static | .935954 | .982541 | 1.085862 | 1.249280 | 14.975263 |
| v0.4 coupled | .905175 | 1.002210 | 1.610641 | 2.226807 | 14.890326 |
| v0.4 frozen marginal | .825150 | .888238 | 1.286882 | 1.548049 | 13.602404 |
| Capacity-only | .850968 | .950904 | 1.706178 | 2.901733 | 14.015481 |
| Shape-only | .884285 | .919700 | 1.095555 | 1.306399 | 14.277482 |
| Joint | .805049 | .896094 | 1.623935 | 2.918540 | 13.396564 |
| Conventional tensor joint | .805049 | .896094 | 1.623935 | 2.918540 | 13.396564 |

168 simulations. Aggregate protocol hypothesis passes: total cost -10.03% vs old coupled, -4.42% vs capacity-only, and lower mean damage peak vs capacity-only. Joint wins 17/24 vs capacity-only. Worst peak slightly higher than capacity-only and substantially higher than static or old frozen marginal; no claim of universal resilience. Joint allocates mean .773958 motion to shape and 7.219792 to capacity (about 9.68% of available motion to shape). Maximum budget, Kirchhoff and power residuals 1.42e-14, 2.44e-15 and 1.78e-15; floor .15, maximum joint motion 8+5e-15. Initial run had near-tie roundoff divergence up to .002859 between equivalent metric arms. Deterministic first-index tie tolerance 1e-11 fixed it on the same seeds; this is a post-run numerical correction, not independent validation. Final max difference 8.88e-15. Conventional math is equivalent, so no unique benefit of Matrix Pi notation established.

Local unittest discovery ran 81/81 (10 new, 71 earlier), 5.13 s. Run python -m unittest -v test_marginal and python marginal.py > results.json with NumPy 2.3.5 and SciPy 1.17.0. Tested source hashes marginal.py 3bcf9a8043ac9294bdc6ef31b01cf8c41fc58dac, test_marginal.py 4b61902869c6fb5e46210355815b5c827ff6cb73. Full historical repository CI and BZ/Chern simulation not run. No gold or score promotion. Next add hard damage-peak guard and evaluate on independently seeded graph topologies.
