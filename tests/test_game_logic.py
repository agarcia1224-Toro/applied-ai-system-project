import pytest

# Shared logic helpers used by the game's automated checks.
from logic_utils import (
    check_guess,
    create_minesweeper_board,
    get_range_for_difficulty,
    parse_guess,
    reveal_minesweeper_cells,
    update_score,
)


# Number Guessing Game: difficulty ranges and input validation.
@pytest.mark.parametrize(
    ('difficulty', 'expected'),
    [('Easy', (1, 20)), ('Normal', (1, 50)), ('Hard', (1, 100)), ('Unknown', (1, 100))],
)
def test_difficulty_range(difficulty, expected):
    assert get_range_for_difficulty(difficulty) == expected


@pytest.mark.parametrize(
    ('raw', 'expected'),
    [
        ('14', (True, 14, None)),
        ('14.0', (True, 14, None)),
        (None, (False, None, 'Enter a guess.')),
        ('   ', (False, None, 'Enter a guess.')),
        ('abc', (False, None, 'That is not a number.')),
        ('14.5', (False, None, 'Enter a whole number.')),
        ('inf', (False, None, 'Enter a whole number.')),
    ],
)
def test_parse_guess(raw, expected):
    assert parse_guess(raw) == expected


# Number Guessing Game: result hints and score updates.
@pytest.mark.parametrize(
    ('guess', 'secret', 'outcome', 'hint'),
    [
        (50, 50, 'Win', 'Correct!'),
        (60, 50, 'Too High', 'LOWER!'),
        (40, 50, 'Too Low', 'HIGHER!'),
    ],
)
def test_check_guess_outcome_and_hint(guess, secret, outcome, hint):
    actual_outcome, actual_hint = check_guess(guess, secret)
    assert actual_outcome == outcome
    assert hint in actual_hint


def test_win_score_uses_attempt_count():
    assert update_score(0, 'Win', 1) == 80
    assert update_score(10, 'Win', 3) == 70


def test_wrong_guess_never_makes_score_negative():
    assert update_score(0, 'Too Low', 1) == 0
    assert update_score(-5, 'Too High', 2) == 0
    assert update_score(25, 'Too High', 2) == 25


# Mine Sweeper: mine placement, adjacent counts, and safe flood reveal.
def test_minesweeper_board_keeps_first_cell_safe_and_counts_mines():
    safe_cell = (2, 2)
    mines, adjacent_counts = create_minesweeper_board(6, 8, safe_cell)
    assert len(mines) == 8
    assert safe_cell not in mines
    assert len(adjacent_counts) == 36
    for row in range(6):
        for col in range(6):
            expected = sum(
                (row + dr, col + dc) in mines
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if (dr, dc) != (0, 0)
                and 0 <= row + dr < 6
                and 0 <= col + dc < 6
            )
            assert adjacent_counts[(row, col)] == expected


def test_minesweeper_reveal_expands_but_respects_flags():
    size = 3
    mines = set()
    adjacent_counts = {(row, col): 0 for row in range(size) for col in range(size)}
    revealed = set()
    flags = {(2, 2)}
    reveal_minesweeper_cells((0, 0), mines, adjacent_counts, revealed, flags, size)
    assert len(revealed) == 8
    assert (2, 2) not in revealed
