import math
import random


# Number Guessing Game helper functions.
# Return the inclusive guess range for the selected difficulty.
def get_range_for_difficulty(difficulty: str):
    """Return the inclusive number range for a difficulty."""
    ranges = {'Easy': (1, 20), 'Normal': (1, 50), 'Hard': (1, 100)}
    return ranges.get(difficulty, (1, 100))


# Validate input and convert a whole-number guess to an integer.
def parse_guess(raw: str | None):
    """Parse a whole-number guess; return (ok, value, error_message)."""
    if raw is None or str(raw).strip() == '':
        return False, None, 'Enter a guess.'
    try:
        number = float(raw)
    except (TypeError, ValueError):
        return False, None, 'That is not a number.'
    if not math.isfinite(number) or not number.is_integer():
        return False, None, 'Enter a whole number.'
    return True, int(number), None


# Compare the player's guess with the secret and return a hint.
def check_guess(guess, secret):
    """Compare a guess and return (outcome, player-facing hint)."""
    secret_value = int(secret)
    if guess == secret_value:
        return 'Win', '\U0001F389 Correct!'
    if guess > secret_value:
        return 'Too High', '\U0001F4C8 Go LOWER!'
    return 'Too Low', '\U0001F4C9 Go HIGHER!'


# Apply win points while keeping the score nonnegative.
def update_score(current_score: int, outcome: str, attempt_number: int):
    """Add win points; prevent an incorrect guess from making score negative."""
    if outcome == 'Win':
        points = max(10, 100 - 10 * (attempt_number + 1))
        return current_score + points
    return max(0, current_score)


# Mine Sweeper board helper functions.
# Place mines safely and count each cell's adjacent mines.
def create_minesweeper_board(size: int, mine_count: int, safe_cell: tuple[int, int]):
    """Place mines away from the first revealed cell and return neighbor counts."""
    if size < 1 or not 0 <= mine_count < size * size:
        raise ValueError('Mine count must fit on a positive-sized board.')
    row, col = safe_cell
    if not (0 <= row < size and 0 <= col < size):
        raise ValueError('The safe cell must be inside the board.')
    candidates = [
        (r, c)
        for r in range(size)
        for c in range(size)
        if (r, c) != safe_cell
    ]
    mines = set(random.sample(candidates, mine_count))
    adjacent_counts = {}
    for r in range(size):
        for c in range(size):
            adjacent_counts[(r, c)] = sum(
                (r + dr, c + dc) in mines
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if (dr, dc) != (0, 0)
                and 0 <= r + dr < size
                and 0 <= c + dc < size
            )
    return mines, adjacent_counts


# Reveal a safe cell and expand across connected zero-count cells.
def reveal_minesweeper_cells(start_cell, mines, adjacent_counts, revealed, flags, size):
    """Reveal a cell and expand through zero-count neighbors, skipping flags."""
    pending = [start_cell]
    while pending:
        cell = pending.pop()
        if cell in revealed or cell in flags or cell in mines:
            continue
        revealed.add(cell)
        if adjacent_counts[cell] == 0:
            row, col = cell
            for row_offset in (-1, 0, 1):
                for col_offset in (-1, 0, 1):
                    neighbor = (row + row_offset, col + col_offset)
                    if (
                        0 <= neighbor[0] < size
                        and 0 <= neighbor[1] < size
                        and neighbor not in revealed
                        and neighbor not in mines
                    ):
                        pending.append(neighbor)
