from interaction_v10 import (
    BASE_CONDUCTANCE_CAP,
    BASE_SHAPE,
    CONDUCTANCE_CAP_LEVELS,
    SHAPE_LEVELS,
    _chern_labels,
    _grid,
    _interaction_contrast,
)


def test_interaction_grid_is_complete_and_uses_default_center():
    grid = _grid()
    assert len(grid) == 9
    assert len(set(grid)) == 9
    assert {shape for shape, _ in grid} == set(SHAPE_LEVELS)
    assert {cap for _, cap in grid} == set(CONDUCTANCE_CAP_LEVELS)
    assert (BASE_SHAPE, BASE_CONDUCTANCE_CAP) in grid


def test_additive_response_has_zero_interaction_contrast():
    # y(a,c) = 2a + 3c has no cross-factor term.
    y_ac = 2 * 1.0 + 3 * 1.0
    y_a0c = 2 * 0.0 + 3 * 1.0
    y_ac0 = 2 * 1.0 + 3 * 0.0
    y_a0c0 = 0.0
    assert _interaction_contrast(y_ac, y_a0c, y_ac0, y_a0c0) == 0.0


def test_cross_term_is_detected_by_interaction_contrast():
    # y(a,c) = a + c + 2ac; the difference-in-differences is exactly 2.
    y_ac = 1 + 1 + 2 * 1 * 1
    y_a0c = 0 + 1 + 2 * 0 * 1
    y_ac0 = 1 + 0 + 2 * 1 * 0
    y_a0c0 = 0
    assert _interaction_contrast(y_ac, y_a0c, y_ac0, y_a0c0) == 2


def test_chern_replay_covers_clean_damaged_and_final_states():
    row = {
        "clean": {"chern": -1, "chern_fine_grid": -1},
        "initial": {"chern": 0, "chern_fine_grid": 0},
        "final": {"chern": -1, "chern_fine_grid": -1},
    }
    assert _chern_labels(row) == ((-1, -1), (0, 0), (-1, -1))
