# AMG-M03 — CAD geometry compression
2026-12-12. Isolated follow-up to [M02](https://github.com/RDM3DC/TopEquations/pull/66), main base 41c8dc2d47d842c1e8d48a83c274f643755ba4c6. No production integration.

## Protocol and execution
Python 3.13.5, NumPy 2.3.5, CadQuery 2.8.0, system libzstd 1.5.7. Run `OPENBLAS_NUM_THREADS=1 python benchmark.py` with dependencies installed. Three reproducible constructed B-rep solids (flange, support bracket, grooved pulley), valid by OpenCascade isValid. Tessellate in mm at linear .08 and angular .15; independent fine solids at .015 and .04. Three sequences per solid, nine frames each: restricted Z-axis quarter-turn rigid motion, same plus 1% randomly selected vertex Z edits, and vertex reorder plus finer remesh at step four. Seed 20261212. Earlier exploratory runs at .015 linear and unchanged .15 angular yielded identical mesh counts, even with fresh solid; adjusted angular tolerance and assert different vertex count before final run. This changes the test fixture, not codec parameters; no claim of preregistration or held-out generalization. Fine remesh is a tessellation change, not a claim of changed CAD solid topology.

Representation is indexed little-endian float32 vertex coordinates and uint32 triangle indices, with counts. It is not lossless relative to original B-rep, STEP, STL normals or material metadata. Mesh edits are synthetic and not asserted to maintain valid solids. Byte exactness checked against serialized input mesh snapshots, 81 distinct frame instances x 5 modes x 3 repeats = 1215 comparisons. Timing sums medians per sequence over three repeats on one host; no measured RSS/VRAM or random access guarantee.

Baselines ZIP Deflate level 6 on whole packed stream; Zstd level 3 on whole stream; per-frame Zstd; best raw/XOR residual + Zstd per frame; proposed transform mode extends last baseline. It searches 4 rotations, samples up to 64 corresponding vertices, estimates translation by median, then uses exact XOR correction and picks the smallest emitted record including 13 transform bytes, mode and framing. Unknown arbitrary rotations and vertex correspondences are out of scope. Conventional rigid prediction plus XOR is an exact interpretation of the method; no novel geometry proof.

## Results
| Codec | Bytes | Encoding ms | Decoding ms |
|---|---:|---:|---:|
| Raw framed | 6626268 | — | — |
| ZIP | 2107499 | 358.1056 | 19.9275 |
| Zstd stream | 1695480 | 25.0541 | 6.4500 |
| Zstd frames | 2198847 | 27.9290 | 8.5077 |
| XOR delta | 1674795 | 47.4710 | 7.7887 |
| Transform | 1478828 | 63.9816 | 8.1102 |

Transform discovery costs 9.9514 ms included in encoding. Transform wins aggregate bytes, loses to ZIP on combined reordered/remesh subset (1384107 vs 1338895 bytes), ties conventional per-frame fallback on those cases. All 48 rigid/local-edit transitions use T mode; all 27 reordered/remesh frames use raw Zstd. ZIP/Zstd tuning beyond fixed levels not tested. No general codec supremacy. The benchmark files are research only and full repo CI, independent replication, arbitrary rotations, imported real-world assets, B-rep reconstruction and production integration are pending.

Source Git blob 06ac8a5b2f09116de162b281beffbce67bee379f matches executed local source (SHA256 81663180cce2d02389d8537de35883371ef9b45a66a7eadfc588f966eb1bb584). Results JSON is a numerical reserialization of the final executed receipt (original SHA256 5d2fd1092cd0240ac8e4d104248cf4a27a7cfaa261234b0e4f17c86bca210ed2), not a byte-identical copy. No Gold, ranking or certificate changes. Next: exact correspondence/reordering handling and adaptive codec selection with all costs, against strong matched conventional mesh predictors.
