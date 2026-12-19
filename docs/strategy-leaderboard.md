# Strategy leaderboard

Open the Strategy leaderboard in `docs/atlas.html`. Choose a problem, size and seed, then compare the same instance with each strategy. Select a row to inspect its solution. Use the exact-solver switch to compare against an exhaustive dynamic program. The JSON export includes the instance, scores, solutions, bound and reference result.

## What is certified?

For a minimization problem, a feasible tour of cost U and a lower bound L imply L ≤ optimum ≤ U. For maximization, a feasible selection of value V and an upper bound B imply V ≤ optimum ≤ B. Equality certifies optimality. A better feasible result proves a candidate is not optimal. If neither a bound nor an exact result settles the question, the best result remains uncertified.

For the symmetric metric traveling salesman problem, the bound is the minimum spanning tree on all cities except the first, plus the two cheapest edges incident to the first city. Removing that city from any tour leaves a spanning path, which costs at least the spanning tree. The two edges cost at least the two cheapest. The exact solver uses the Held–Karp subset recurrence D(S,j) = min over k in S minus {j} of D(S minus {j},k) + d(k,j), starting at city 0. Closing the best full-set path gives an optimal tour. The implementation limits TSP to 14 cities.

The knapsack bound solves the fractional relaxation in descending value-per-weight order and floors its value. Every feasible 0/1 selection is feasible for the relaxation. Capacity-based dynamic programming checks the exact integer optimum.

## Strategies and scope

TSP compares nearest neighbor, nearest neighbor with 2-opt, multi-start 2-opt, double tree and Christofides. Double tree and Christofides have 2 and 1.5 approximation bounds respectively for symmetric metric costs. This implementation uses subset dynamic programming for Christofides' matching. Knapsack compares value per weight, highest value, lightest first and the better of ratio greedy or the best single item.

The 20-seed study ranks by mean relative distance from the exact optimum, then worst distance. Ties in per-instance wins count for each strategy. The study uses the selected synthetic generator, size and layout or capacity. Results can change on other distributions and do not prove a universal best strategy. A zero optimum in knapsack gives zero regret because every feasible score is then zero.

Custom TSP input may contain integer coordinates or a symmetric positive integer metric matrix. Coordinates use ceiling Euclidean distances. Matrix-only plots are schematic. Custom knapsack input uses positive integer weights and values. The editor lists accepted limits.

## Reproduce checks

Run `node tools/test_strategies.cjs` for brute-force comparisons and input validation. Run `node tools/test_strategy_ui.cjs` for control wiring using a DOM stub. Run `node tools/test_atlas.cjs` for the full Atlas regression suite.

Use `python tools/build_atlas_standalone.py` to build a portable HTML export. The browser controls have not been validated in a real browser in this environment.
