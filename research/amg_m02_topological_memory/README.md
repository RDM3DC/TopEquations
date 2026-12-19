# AMG-M02 — Tensor Geometry and Topological Memory
2026-12-12. Independent research branch based on main 41c8dc2d47d842c1e8d48a83c274f643755ba4c6; companion to [AMG-M01 PR 65](https://github.com/RDM3DC/TopEquations/pull/65). No dependency on merging M01.

## Mathematical contract
A site has three quantized symmetric-log-matrix coefficients, each in {-127,...,127}, encoded by adding 127. For m=3N coefficients and alphabet q=255, arbitrary states number q^m. A fixed-length injective binary representation needs ceil(log2(q^m)) bits. Given a known previous state and known bijective transport, exactly k changed positions have choose(m,k)*(q-1)^k possibilities, giving conditional fixed-length bound ceil(log2(choose(m,k)*(q-1)^k)). This is a counting theorem, not a general per-instance lower bound for variable-length codes. It does not require or establish a new fundamental constant. The matrix exp mapping is conceptual; exactness here refers to quantized log coefficients, not arbitrary real geometry or floating-point exponentiation.

An enumerative code ranks the subset and the nonzero modular residual values jointly; this is injective and achieves the conditional bound up to 7 bits of byte padding. It also stores 1 mode byte and 2 bytes for k. If this is not smaller than raw plus mode, it stores a raw frame instead. The first frame costs m bytes, fixed decoder conventions (m, steps, q, transport, parity, ordering) are shared for all arms and not charged. There is no free per-instance learned dictionary. A production format would need framing/versioning and metadata. The fixed topology is the core-reflection J=diag(1,-1) from M01; conjugation negates the off-diagonal coefficient. Ordinary frame normalization by known parity gives the same predictor residual support and alphabet. Hence it yields identical encoded lengths, a decisive conventional control, not a novel compression theorem.

## Experiment and replay
Run with modern Node.js (BigInt support):
```sh
node research/amg_m02_topological_memory/benchmark.js > replay.json
```
Executed directly in a JavaScript V8 runtime; no external dependencies. Fixed experiment design encoded in source: four deterministic xorshift seeds 171–174, sizes 32, 256, 1024 sites, 8 transitions plus anchor, three regimes (transport-only, exactly rounded 1% coefficient changes after transport, independent random coefficients). Pseudorandom generation is not cryptographic or a claim of uniformly random real geometry. All arms see the same samples. Ordinary delta predicts identity, topology-aware delta predicts reflection, conventional control normalizes each frame to reference parity then uses the same ordinary delta codec. Every arm emits bytes and decodes from bytes, not merely a size estimate. Raw comparison counts exact coefficient bytes without mode headers, an intentionally conservative baseline for savings. No timing or full CAD mesh/STEP test, no gzip/zstd or production codec comparison.

## Results
36 streams, 288 transitions, 864 exact decoded frames, 2046 exhaustive subset rank/unrank cases for m=1..10, 194 conditional sparse payload bound checks (0–7 bits padding), 288 same-size matched-control checks; 94 topology raw fallbacks. No exceptions in executed assertions. At 1024 sites (4 streams, 36 snapshots including anchors):
| Regime | Raw bytes | Ordinary delta | Topology delta | Conventional normalized |
|---|---:|---:|---:|---:|
| Transport only | 110592 | 56216 | 12384 | 12384 |
| Sparse 1% | 110592 | 56996 | 14368 | 14368 |
| Independent | 110592 | 110622 | 110622 | 110622 |

For sparse 1% at 1024 sites, conditional payload uses 15872 bits vs 15808 lower-bound bits across 32 transitions (64 padding bits total); anchor and record headers are additional. Random independent data is essentially incompressible for this model and mode overhead can expand it. No random access or reverse-only rollback claim: reconstruct from the anchor and retained sequence. The encoder is deliberately a prototype; malformed inputs and runtime resource constraints are not comprehensively tested. Full repository CI and independent replay pending.

## External evidence and next step
OpenAI [Euclidean geometry in the asymptotic spectrum of tensors, Nov 24 2026](https://github.com/openai/math/tree/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026) studies tensor-network costs in an arithmetic-complexity framework; it does not directly prove this codec's storage bounds. No formal import or proof audit performed. The bounds here are elementary independent counting arguments, with no claim of new mathematics. Novelty gate fails because matched conventional normalization equals topology-aware storage. No changes to main, equations, rankings, certificates or Gold. Next candidate: measured end-to-end CAD or mesh sequences with known and unknown transforms, charge transform metadata and compare against zstd and conventional temporal predictors at identical exactness, including encoding/decoding cost.
