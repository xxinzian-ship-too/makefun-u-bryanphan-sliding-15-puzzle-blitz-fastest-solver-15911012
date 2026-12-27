#!/usr/bin/env python3
"""Sliding 15-Puzzle Blitz: minimum single-tile slides to solve a 4x4 board.

IDA* search guided by Manhattan distance plus linear conflicts (an
admissible heuristic, so the first solution found is optimal). Reads
4 lines of 4 space-separated integers (0 = blank) from stdin and prints
the minimum number of moves. Stdlib only, deterministic.
"""
import sys

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from heuristics import is_solved, lower_bound

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0)
# Manhattan distance of each tile from each cell.
DIST = [[0] * 16 for _ in range(16)]
for tile in range(1, 16):
    gr, gc = divmod(tile - 1, 4)
    for cell in range(16):
        r, c = divmod(cell, 4)
        DIST[tile][cell] = abs(r - gr) + abs(c - gc)
NEIGHBORS = []
for cell in range(16):
    r, c = divmod(cell, 4)
    ns = []
    if r > 0: ns.append(cell - 4)
    if r < 3: ns.append(cell + 4)
    if c > 0: ns.append(cell - 1)
    if c < 3: ns.append(cell + 1)
    NEIGHBORS.append(ns)

def heuristic(board):
    total = 0
    for cell, tile in enumerate(board):
        if tile:
            total += DIST[tile][cell]
    # Linear conflicts: two tiles in their goal row/column, reversed.
    for r in range(4):
        seen = []
        for c in range(4):
            tile = board[r * 4 + c]
            if tile and (tile - 1) // 4 == r:
                seen.append((tile - 1) % 4)
        for i in range(len(seen)):
            for j in range(i + 1, len(seen)):
                if seen[i] > seen[j]:
                    total += 2
    for c in range(4):
        seen = []
        for r in range(4):
            tile = board[r * 4 + c]
            if tile and (tile - 1) % 4 == c:
                seen.append((tile - 1) // 4)
        for i in range(len(seen)):
            for j in range(i + 1, len(seen)):
                if seen[i] > seen[j]:
                    total += 2
    return total

def solve(start):
    if is_solved(start):
        return 0
    board = list(start)
    # Cross-check the inline heuristic against the helper module's
    # independent lower bound; both are admissible, so take the max.
    bound = max(heuristic(board), lower_bound(board))
    while True:
        nxt = [None]
        found = dfs(board, board.index(0), 0, bound, -1, nxt)
        if found is not None:
            return found
        bound = nxt[0]

def dfs(board, blank, g, bound, prev_blank, nxt):
    h = heuristic(board)
    f = g + h
    if f > bound:
        if nxt[0] is None or f < nxt[0]:
            nxt[0] = f
        return None
    if h == 0:
        return g
    # Try moves that reduce the heuristic first.
    moves = []
    for nb in NEIGHBORS[blank]:
        if nb == prev_blank:
            continue
        board[blank], board[nb] = board[nb], board[blank]
        moves.append((heuristic(board), nb))
        board[blank], board[nb] = board[nb], board[blank]
    moves.sort()
    for _, nb in moves:
        board[blank], board[nb] = board[nb], board[blank]
        found = dfs(board, nb, g + 1, bound, blank, nxt)
        board[blank], board[nb] = board[nb], board[blank]
        if found is not None:
            return found
    return None

def main():
    nums = [int(x) for x in sys.stdin.read().split()]
    if len(nums) != 16:
        print("expected 16 integers", file=sys.stderr)
        return 1
    print(solve(tuple(nums)))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
