# Competitive Programming Slides

PDF lecture slides for a structured introduction to competitive programming.

The decks cover problem-solving habits, complexity analysis, common algorithms,
data structures, graph algorithms, dynamic programming, and constructive
techniques.

## Practice

[Browse the problem set](https://lifeadventurer.github.io/competitive-programming-slides/) or view the [catalog](practice.json).
Filter by topic, difficulty, platform, and whether a problem appears in the slides.
Select **Hide solved problems** to skip completed problems in the list,
copied links, and random picks. Your progress and this preference stay in
your browser. Shared links include only the search and other filters.
Reset clears the filters without erasing progress.

To preview locally, run `python3 -m http.server 8000` in this directory and open
`http://localhost:8000/`.

To run the browser regression tests, keep the preview server running and use
Node.js 20+, the `playwright` package, and Google Chrome in a second terminal.

```bash
npm install --no-save --package-lock=false playwright
node --test tests/practice.test.cjs
```

## Topics

- [Introduction and Time Complexity](intro_cp/)
- [Basic Data Structures](basic_ds/)
- [Hash Tables and Custom Hashing](hashing/)
- [Ordered Maps, Sets and Order Statistics](ordered_ds/)
- [Sorting](sorting/)
- [Coordinate Compression](compression/)
- [Binary Search](binary_search/)
- [Two Pointers](two_pointers/)
- [Greedy Algorithms](greedy/)
- [Greedy Scheduling with Heaps and Multisets](adv_greedy/)
- [Dynamic Programming](dynamic_programming/)
- [Constructive Algorithms](constructive/)
- [Graph Basics](basic_graph/)
- [Disjoint Set Union](dsu/)
- [Tree Algorithms](tree_algorithms/)
- [Lowest Common Ancestor and Binary Lifting](lca/)
- [Centroid Decomposition](centroid/)
- [Heavy-Light Decomposition](hld/)
- [Rerooting Dynamic Programming](rerooting/)
- [Directed Acyclic Graphs](dag/)
- [Minimum Spanning Trees](mst/)
- [Shortest Path Algorithms](shortest_path/)
- [Advanced Range Data Structures](adv_ds/)

Each topic may include both presentation slides and a handout version.
Lecture sources and animations are maintained in the
[lectures repository](https://github.com/lifeadventurer/competitive-programming-lectures).

## Usage

These materials are intended for educational use. You may view and share the
repository link, but please do not repost or redistribute the PDFs without
permission.

## License

Copyright © 2026 Sean. All rights reserved unless otherwise stated.
