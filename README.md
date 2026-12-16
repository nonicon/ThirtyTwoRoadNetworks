# ThirtyTwoRoadNetworks

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/nonicon/ThirtyTwoRoadNetworks/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/nonicon/ThirtyTwoRoadNetworks/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

The fastest multi-source shortest paths over up to 32 weighted directed
road networks, in pure standard-library Python.

## Problem

Each run reads one input file holding T maps (1 to 32). A map has N nodes
(1 to 5,000), M one-way roads (0 to 25,000) with lengths from 0 to
1,000,000, and S dispatch hubs (1 to 10). For every map the program writes
one line: the number of nodes reachable from any hub and the sum of their
shortest distances from the nearest hub.

## Approach

One multi-source Dijkstra run per map, seeded with every hub at distance
zero, settles each reachable node exactly once and accumulates the count
and distance sum as nodes settle. The implementation is tuned for the
0.75-second per-test cap:

- The whole input is parsed in a single C-level pass with
  `bytes.split` and `map(int, ...)`.
- Each road is packed into one integer, `(target << 20) | length`, so
  adjacency lists hold plain ints and relaxation is two bit operations.
- Heap entries are packed as `(distance << 13) | node`, so every heap
  comparison is a single-integer compare.
- The C heap primitives come from `_heapq` directly, avoiding the
  compile cost of the Python-level `heapq` module on every run.
- Adjacency is built by zipping one iterator over the flat road triples
  with itself, with no intermediate slice lists.
- The run stops as soon as every node is settled.

Answers are written to `/output/<id>.out` for the single
`/input/<id>.in` file (the `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`
environment variables override those directories when set).

## Verification

- All three public examples from the bounty kit pass byte-for-byte.
- 300 random small map sets (zero-length, parallel and self-loop roads,
  unreachable parts, lengths up to 1,000,000) match an independent
  Bellman-Ford implementation exactly.
- Synthetic worst-case sets at the hidden-test scale (about 64,000 to
  80,000 roads, including a 5,000-node / 25,000-road map and a 32-map
  test) finish in roughly 0.11 to 0.16 seconds per whole process run
  locally, well inside the 0.75-second cap.

## License

MIT. See [LICENSE](LICENSE).
