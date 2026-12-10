from interaction_v10_fresh import (
    BASE_CAP,
    BASE_SHAPE,
    CELLS,
    FRESH_CASES,
    JOINT_CELL,
    _interaction_contrast,
)


def test_fresh_cohort_has_ten_unique_new_seed_cases():
    seeds = [case[2] for case in FRESH_CASES]
    assert len(FRESH_CASES) == 10
    assert len(set(seeds)) == 10
    assert all(seed >= 40000 for seed in seeds)


def test_fresh_grid_contains_baseline_both_single_factors_and_joint_cell():
    assert len(CELLS) == 4
    assert len(set(CELLS)) == 4
    assert (BASE_SHAPE, BASE_CAP) in CELLS
    assert (0.4, BASE_CAP) in CELLS
    assert (BASE_SHAPE, 0.10) in CELLS
    assert JOINT_CELL == (0.4, 0.10)
    assert JOINT_CELL in CELLS


def test_binary_interaction_contrast_detects_joint_response():
    # Joint cell differs from both single-factor cells: 1 - 0 - 0 + 0 = 1.
    assert _interaction_contrast(1, 0, 0, 0) == 1
