"""Futoshiki Blitz: bitmask candidates, queue propagation, MRV search.

Reads T puzzles from /input/<id>.in (the only file there) and writes the
solved grids to /output/<id>.out. Falls back to stdin/stdout when /input
has no .in file (local sample). Each puzzle has a unique solution.
"""
import os
import sys


def solve_one(n, grid, cons):
    nn = n * n
    full = (1 << n) - 1
    masks = [full] * nn
    for i, val in enumerate(grid):
        if val:
            masks[i] = 1 << (val - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(
                [r * n + cc for cc in range(n) if cc != c]
                + [rr * n + c for rr in range(n) if rr != r]
            )
    greater = [[] for _ in range(nn)]  # greater[a]: cells that must exceed a
    smaller = [[] for _ in range(nn)]  # smaller[b]: cells that must stay under b
    for a, b in cons:
        greater[a].append(b)
        smaller[b].append(a)

    def propagate(masks, queue):
        inqueue = bytearray(nn)
        for cell in queue:
            inqueue[cell] = 1
        while queue:
            cell = queue.pop()
            inqueue[cell] = 0
            mask = masks[cell]
            if mask == 0:
                return False
            if mask & (mask - 1) == 0:  # single value: leaves row and column
                keep = ~mask
                for peer in peers[cell]:
                    if masks[peer] & mask:
                        masks[peer] &= keep
                        if masks[peer] == 0:
                            return False
                        if not inqueue[peer]:
                            inqueue[peer] = 1
                            queue.append(peer)
            low = (mask & -mask).bit_length()  # smallest possible value
            high = mask.bit_length()  # largest possible value
            for b in greater[cell]:  # b > cell >= low, so b > low
                trimmed = masks[b] & ~((1 << low) - 1)
                if trimmed != masks[b]:
                    if trimmed == 0:
                        return False
                    masks[b] = trimmed
                    if not inqueue[b]:
                        inqueue[b] = 1
                        queue.append(b)
            for a in smaller[cell]:  # a < cell <= high, so a < high
                trimmed = masks[a] & ((1 << (high - 1)) - 1)
                if trimmed != masks[a]:
                    if trimmed == 0:
                        return False
                    masks[a] = trimmed
                    if not inqueue[a]:
                        inqueue[a] = 1
                        queue.append(a)
        return True

    units = [[r * n + c for c in range(n)] for r in range(n)] + [
        [r * n + c for r in range(n)] for c in range(n)
    ]

    def hidden_singles(masks):
        # A value with only one candidate cell in a row/column is forced;
        # minimal-clue puzzles often need this beyond naked-single rules.
        changed = True
        while changed:
            changed = False
            for unit in units:
                for value in range(n):
                    bit = 1 << value
                    spot = -1
                    for cell in unit:
                        if masks[cell] & bit:
                            if spot >= 0:
                                spot = -2
                                break
                            spot = cell
                    if spot == -1:
                        return False
                    if spot >= 0 and masks[spot] != bit:
                        masks[spot] = bit
                        if not propagate(masks, [spot]):
                            return False
                        changed = True
        return True

    def search(masks):
        if not hidden_singles(masks):
            return None
        cell = -1
        best = n + 1
        for i, mask in enumerate(masks):
            cnt = mask.bit_count()
            if 1 < cnt < best:
                best = cnt
                cell = i
                if cnt == 2:
                    break
        if cell < 0:
            return masks
        mask = masks[cell]
        while mask:
            bit = mask & -mask
            mask ^= bit
            trial = masks[:]
            trial[cell] = bit
            if propagate(trial, [cell]):
                solved = search(trial)
                if solved is not None:
                    return solved
        return None

    if not propagate(masks, list(range(nn))):
        return None
    solved = search(masks)
    return [mask.bit_length() for mask in solved]


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        values = solve_one(n, grid, cons)
        for r in range(n):
            out.append(" ".join(map(str, values[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    names = []
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        pass
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
