import os
import sys

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton elimination + inequality bound trimming + hidden singles
# in dirty rows/columns), MRV branching, least-constraining value order.

_TABLES = {}


def _tables(n):
    t = _TABLES.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        rowbit = [1 << (i // n) for i in range(n * n)]
        colbit = [1 << (i % n) for i in range(n * n)]
        t = (peers, units, rowbit, colbit)
        _TABLES[n] = t
    return t


def solve_puzzle(n, givens, ineqs):
    """givens: list of n*n ints (0 = empty). ineqs: list of (small, big) cell
    indices meaning value[small] < value[big]. Returns list of singleton masks."""
    m_cells = n * n
    full = (1 << n) - 1
    peers, units, rowbit, colbit = _tables(n)
    # less[i]: cells that must be smaller than i; greater[i]: cells bigger than i
    less = [[] for _ in range(m_cells)]
    greater = [[] for _ in range(m_cells)]
    for a, b in ineqs:
        greater[a].append(b)
        less[b].append(a)
    # keep_gt[v]: bits with value > v ; keep_lt[v]: bits with value < v
    keep_gt = [full & (-1 << v) for v in range(n + 1)]
    keep_lt = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 2)]

    def propagate(masks, queue):
        inq = bytearray(m_cells)
        dr = 0
        dc = 0
        for i in queue:
            inq[i] = 1
            dr |= rowbit[i]
            dc |= colbit[i]
        while True:
            while queue:
                i = queue.pop()
                inq[i] = 0
                m = masks[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    nm = ~m
                    for p in peers[i]:
                        pm = masks[p]
                        if pm & m:
                            pm &= nm
                            if pm == 0:
                                return False
                            masks[p] = pm
                            dr |= rowbit[p]
                            dc |= colbit[p]
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                if greater[i] or less[i]:
                    # i < each greater cell: it must exceed min(i)
                    keep = keep_gt[(m & -m).bit_length()]
                    for b in greater[i]:
                        bm = masks[b] & keep
                        if bm != masks[b]:
                            if bm == 0:
                                return False
                            masks[b] = bm
                            dr |= rowbit[b]
                            dc |= colbit[b]
                            if not inq[b]:
                                inq[b] = 1
                                queue.append(b)
                    # each less cell < i: it must stay below max(i)
                    keep = keep_lt[m.bit_length()]
                    for a in less[i]:
                        am = masks[a] & keep
                        if am != masks[a]:
                            if am == 0:
                                return False
                            masks[a] = am
                            dr |= rowbit[a]
                            dc |= colbit[a]
                            if not inq[a]:
                                inq[a] = 1
                                queue.append(a)
            if not (dr or dc):
                return True
            # hidden singles in dirty rows/columns only
            todo_r, todo_c = dr, dc
            dr = dc = 0
            sweep = []
            u = 0
            while todo_r:
                if todo_r & 1:
                    sweep.append(units[u])
                todo_r >>= 1
                u += 1
            u = 0
            while todo_c:
                if todo_c & 1:
                    sweep.append(units[n + u])
                todo_c >>= 1
                u += 1
            for unit in sweep:
                once = 0
                twice = 0
                for i in unit:
                    m = masks[i]
                    twice |= once & m
                    once |= m
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    b = singles & -singles
                    singles ^= b
                    for i in unit:
                        if masks[i] & b:
                            if masks[i] != b:
                                if masks[i] & (masks[i] - 1) == 0:
                                    return False
                                masks[i] = b
                                dr |= rowbit[i]
                                dc |= colbit[i]
                                if not inq[i]:
                                    inq[i] = 1
                                    queue.append(i)
                            break

    def search(masks):
        # MRV: first cell with fewest candidates (>1)
        best = -1
        best_cnt = n + 1
        for i, m in enumerate(masks):
            cnt = m.bit_count()
            if 1 < cnt < best_cnt:
                best_cnt = cnt
                best = i
                if cnt == 2:
                    break
        if best < 0:
            return masks
        m = masks[best]
        bits = []
        while m:
            b = m & -m
            m ^= b
            bits.append(b)
        # least-constraining value first: fewest peers still holding it
        counts = []
        for b in bits:
            c = 0
            for p in peers[best]:
                if masks[p] & b:
                    c += 1
            counts.append(c)
        bits = [bits[x] for x in sorted(range(len(bits)),
                                         key=counts.__getitem__)]
        for b in bits:
            new = masks[:]
            new[best] = b
            if propagate(new, [best]):
                r = search(new)
                if r is not None:
                    return r
        return None

    masks = [full] * m_cells
    queue = []
    for i, g in enumerate(givens):
        if g:
            masks[i] = 1 << (g - 1)
            queue.append(i)
    seen = bytearray(m_cells)
    for a, b in ineqs:
        if not seen[a]:
            seen[a] = 1
            queue.append(a)
        if not seen[b]:
            seen[b] = 1
            queue.append(b)
    propagate(masks, queue)
    return search(masks)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = bytearray()
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        cells = n * n
        givens = nums[pos:pos + cells]
        pos += cells
        ineqs = []
        for _ in range(k):
            r1 = nums[pos]
            c1 = nums[pos + 1]
            r2 = nums[pos + 2]
            c2 = nums[pos + 3]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        masks = solve_puzzle(n, givens, ineqs)
        idx = 0
        for _r in range(n):
            for _c in range(n):
                out.append(48 + masks[idx].bit_length())
                out.append(32)
                idx += 1
            out[-1] = 10
    return bytes(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    name = None
    try:
        for fn in os.listdir(in_dir):
            if fn.endswith(".in"):
                name = fn
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
