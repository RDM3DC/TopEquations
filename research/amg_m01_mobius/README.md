# AMG-M01 — Möbius curvature and tensor memory

Isolated research benchmark, 2026-12-12. Base commit: 41c8dc2d47d842c1e8d48a83c274f643755ba4c6. This is distinct from the observatory's AUO-M01.

## Reproduce
Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0.
```sh
python -m pip install numpy==2.3.5 scipy==1.17.0
python research/amg_m01_mobius/mobius_amg_benchmark.py
```
The script writes the adjacent results JSON; preserve the committed original when comparing across platforms. A fresh replay in a temporary directory reproduced the original receipt byte-for-byte.

- 1,000 geometry samples and 1,000 matrix/affine samples; seed 20261212.
- All 16 aggregate numerical checks below absolute tolerance 1e-10.
- Maximum position seam residual 1.2878587085651816e-14; maximum affine rollback residual 8.81239525796218e-15.
- On the standard circular embedded Möbius core, ambient osculating radius R, intrinsic Gaussian curvature -1/(4R^2). Normal reversal changes the sign of the mean curvature and shape operator (with the appropriate coordinate transition), not Gaussian curvature.
- Core tangent transport is a reflection J=diag(1,-1) in the chosen initial frame: the moving-frame connection angle integrates to zero over the core, followed by the orientation-reversing transition. The relative matrix Pi = pi exp(M) transforms by orthogonal conjugation. Two circuits restore pure transported matrices, not arbitrary writing/decay histories.
- Affine memory composition and inversion use recorded exact segment parameters and orthogonal transport. Inversion becomes ill-conditioned for tiny retention. The experiment samples generic affine segments rather than coupling a physical curvature source to the full surface.
- The abstract flat Möbius quotient gives the same core reflection. This is a negative novelty control, not evidence for a new topology or fundamental pi. Conventional tensor transport and affine algebra explain all results. No production, gold, ranking or certificate changes.

## External research comparison
OpenAI's [public math repository](https://github.com/openai/math) is a candidate source for further tensor-geometry and monodromy research. Arithmetic/algebraic monodromy and differential-geometric holonomy are distinct; no imported theorem or Lean proof has been verified against this implementation. No proof of Adaptive Pi, gravity, compression superiority or the Riemann hypothesis is claimed here. Next candidate AMG-M02: specify a reconstruction task, information budget, matched conventional encoding and exactness gate before attempting a tensor-geometry lower bound.

## Original artifact fingerprints (SHA-256)
- mobius_amg_benchmark.py: f074f86d12fca3f47a54e920102f848b2158ac5dc59023aa9e2cc60b2f7d6756
- mobius_amg_results.json: 7a17d8270c9f3e0fe9b5c8e8119cdd2a963281e9483bd04a51b81fa3db87f0cf
Full repository suite and independent external reproduction pending.
