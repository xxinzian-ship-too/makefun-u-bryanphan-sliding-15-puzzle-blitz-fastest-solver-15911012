"""Pure helpers for the 15-puzzle solver: admissible lower bound
(Manhattan distance plus linear conflicts) and blank-move utilities.
Boards are flat row-major tuples of 16 ints, 0 = blank, tiles 1..15.
No function mutates its input; each returns a fresh value."""

SIZE = 4
GOAL = tuple(list(range(1, SIZE * SIZE)) + [0])


def goal_row(tile):
    return (tile - 1) // SIZE


def goal_col(tile):
    return (tile - 1) % SIZE


def manhattan(board):
    """Sum over tiles of grid distance to the tile's goal cell."""
    total = 0
    for index, tile in enumerate(board):
        if tile:
            row, col = divmod(index, SIZE)
            total += abs(row - goal_row(tile)) + abs(col - goal_col(tile))
    return total


def _inversions(tiles):
    """Pairs appearing in reverse of their goal order."""
    return sum(1 for i in range(len(tiles))
               for j in range(i + 1, len(tiles)) if tiles[i] > tiles[j])


def linear_conflict(board):
    """Two extra moves per pair of tiles that sit in their goal row
    or column but in reversed order: one must step aside to let the
    other pass, so Manhattan alone undercounts by at least two."""
    extra = 0
    for row in range(SIZE):
        line = [board[row * SIZE + c] for c in range(SIZE)]
        extra += 2 * _inversions([t for t in line if t and goal_row(t) == row])
    for col in range(SIZE):
        line = [board[r * SIZE + col] for r in range(SIZE)]
        extra += 2 * _inversions([t for t in line if t and goal_col(t) == col])
    return extra


def lower_bound(board):
    """Admissible heuristic used to seed and prune the IDA* search."""
    return manhattan(board) + linear_conflict(board)


def neighbor_indices(blank):
    """Cells the blank can swap with, ordered up, down, left, right."""
    row, col = divmod(blank, SIZE)
    moves = []
    if row > 0:
        moves.append(blank - SIZE)
    if row < SIZE - 1:
        moves.append(blank + SIZE)
    if col > 0:
        moves.append(blank - 1)
    if col < SIZE - 1:
        moves.append(blank + 1)
    return moves


def swap(board, i, j):
    """New board tuple with cells i and j exchanged."""
    cells = list(board)
    cells[i], cells[j] = cells[j], cells[i]
    return tuple(cells)


def is_solved(board):
    return tuple(board) == GOAL
