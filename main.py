#!/usr/bin/env python3
"""KenKen Blitz - exact solver (cage combos + MRV backtracking + forward checking)."""
import sys, os, glob
from itertools import permutations


def read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read(), None
    ins = glob.glob('/input/*.in')
    if len(ins) == 1:
        with open(ins[0]) as f:
            data = f.read()
        stem = os.path.splitext(os.path.basename(ins[0]))[0]
        return data, '/output/%s.out' % stem
    return sys.stdin.read(), None


def write_output(text, outpath):
    if outpath:
        os.makedirs('/output', exist_ok=True)
        with open(outpath, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


def cage_combos(N, target, op, cells):
    k = len(cells)
    combos = []
    # generate tuples via recursion, values 1..N
    def rec(pos, cur):
        if pos == k:
            if op is None:
                ok = cur[0] == target
            elif op == '+':
                ok = sum(cur) == target
            elif op == '*':
                p = 1
                for v in cur: p *= v
                ok = p == target
            elif op == '-':
                ok = abs(cur[0] - cur[1]) == target
            elif op == '/':
                a, b = max(cur), min(cur)
                ok = b != 0 and a % b == 0 and a // b == target
            else:
                ok = False
            if ok:
                combos.append(tuple(cur))
            return
        # pruning for + and *
        if op == '+' and pos > 0:
            s = sum(cur)
            if s >= target:
                return
        if op == '*' and pos > 0:
            p = 1
            for v in cur: p *= v
            if p > target or target % p != 0:
                return
        for v in range(1, N + 1):
            good = True
            for j in range(pos):
                if (cells[j][0] == cells[pos][0] or cells[j][1] == cells[pos][1]) and cur[j] == v:
                    good = False; break
            if not good:
                continue
            cur.append(v); rec(pos + 1, cur); cur.pop()
    rec(0, [])
    return combos


def solve_puzzle(N, cages):
    # cages: list of (target, op, cells, combos)
    cage_of = [[-1] * N for _ in range(N)]
    pos_in_cage = [[-1] * N for _ in range(N)]
    for ci, (target, op, cells, combos) in enumerate(cages):
        for pi, (r, c) in enumerate(cells):
            cage_of[r][c] = ci; pos_in_cage[r][c] = pi
    grid = [[0] * N for _ in range(N)]

    def legal_values(r, c):
        ci = cage_of[r][c]; pi = pos_in_cage[r][c]
        combos = cages[ci][3]
        vals = set()
        for combo in combos:
            ok = True
            for pj, (rr, cc) in enumerate(cages[ci][2]):
                gv = grid[rr][cc]
                if gv and gv != combo[pj]:
                    ok = False; break
            if ok:
                vals.add(combo[pi])
        row_used = {grid[r][cc] for cc in range(N) if grid[r][cc]}
        col_used = {grid[rr][c] for rr in range(N) if grid[rr][c]}
        return [v for v in sorted(vals) if v not in row_used and v not in col_used]

    sys.setrecursionlimit(10000)
    def bt(filled):
        if filled == N * N:
            return True
        # MRV
        best = None; best_vals = None
        for r in range(N):
            for c in range(N):
                if grid[r][c] == 0:
                    vals = legal_values(r, c)
                    if not vals:
                        return False
                    if best_vals is None or len(vals) < len(best_vals):
                        best = (r, c); best_vals = vals
                        if len(vals) == 1:
                            break
            if best_vals is not None and len(best_vals) == 1:
                break
        r, c = best
        for v in best_vals:
            grid[r][c] = v
            if bt(filled + 1):
                return True
            grid[r][c] = 0
        return False
    bt(0)
    return grid


def main():
    data, outpath = read_input()
    lines = [ln.strip() for ln in data.strip().splitlines() if ln.strip() != '']
    if not lines:
        return
    T = int(lines[0])
    idx = 1
    out = []
    for _ in range(T):
        N = int(lines[idx]); idx += 1
        covered = 0
        cages = []
        while covered < N * N:
            toks = lines[idx].split(); idx += 1
            target = int(toks[0])
            if len(toks) > 1 and toks[1] in ('+', '-', '*', '/'):
                op = toks[1]; coord_toks = toks[2:]
            else:
                op = None; coord_toks = toks[1:]
            cells = []
            for i in range(0, len(coord_toks), 2):
                cells.append((int(coord_toks[i]), int(coord_toks[i + 1])))
            covered += len(cells)
            combos = cage_combos(N, target, op, cells)
            cages.append((target, op, cells, combos))
        grid = solve_puzzle(N, cages)
        for r in range(N):
            out.append(' '.join(str(grid[r][c]) for c in range(N)))
    write_output('\n'.join(out) + '\n', outpath)


if __name__ == '__main__':
    main()
