"""ThirtyTwoRoadNetworks: fastest multi-source shortest paths.

For every map in the single input file, one multi-source Dijkstra run
from all dispatch hubs at once yields the reachable-node count and the
sum of shortest distances.  The implementation is tuned for speed:

* the whole input is parsed in one C-level pass (bytes.split + map(int));
* each road is packed into a single integer, (target << 20) | length,
  since lengths stay below 2**20, so adjacency lists hold plain ints;
* heap entries are packed as (distance << 13) | node, since node ids
  stay below 8192, so heap comparisons are single-integer compares;
* the C heap primitives are imported from _heapq directly, avoiding the
  compile cost of the Python-level heapq module on every run.
"""

import os
from _heapq import heappop, heappush


def solve(data):
    """Return the answer lines for the raw input bytes."""
    nums = list(map(int, data.split()))
    pos = 1
    lines = []
    append_line = lines.append
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        adj = [[] for _ in range(n)]
        # A single iterator zipped with itself steps through the flat road triples
        # without building three strided slice lists.
        roads = iter(nums[pos:end])
        for u, v, w in zip(roads, roads, roads):
            adj[u].append((v << 20) | w)
        pos = end

        dist = [1 << 62] * n
        heap = []
        for hub in hubs:
            dist[hub] = 0
            heap.append(hub)  # packed entry: distance 0, node = hub
        # Every hub entry packs distance 0 with its node id, so sorting
        # the at most ten hubs yields a valid heap without a heapify.
        heap.sort()
        count = 0
        total = 0
        push = heappush
        pop = heappop
        while heap:
            entry = pop(heap)
            d = entry >> 13
            u = entry & 8191
            if d != dist[u]:
                continue  # outdated entry, a shorter path settled u
            count += 1
            total += d
            if count == n:
                break  # every node settled, nothing left to learn
            for e in adj[u]:
                nd = d + (e & 1048575)
                v = e >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_line(f"{count} {total}")
    return "\n".join(lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
