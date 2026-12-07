import os, sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, grid, graph, save

S_ = 'added'
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]

# ---------------------------------------------------------------- Number of Islands
P('number-of-islands', ['graph', 'dfs', 'bfs', 'union-find', 'matrix'],
  """Given a grid of '1' (land) and '0' (water), count the islands. An island is a group of land cells connected up, down, left or right; the grid is surrounded by water.""",
  [('grid = ["11110","11010","11000","00000"]', '1'), ('grid = ["11000","11000","00100","00011"]', '3')],
  ['1 ≤ m, n ≤ 300'],
  ['Flood fill (DFS / BFS)'], 'Each time you find unvisited land, that is a new island; flood fill it so none of its cells is counted again.',
  [
    A('Union-Find', 'Every land cell starts as its own set; union it with land to the right and below. Count = land cells − successful unions.', 'O(m·n · α)', 'O(m·n)', '''
      count = number of '1' cells
      for each land cell: for right and down neighbour that is land:
        if union(cell, neighbour): count -= 1
      return count''', '''
      private int[] parent;

      public int numIslands(char[][] grid) {
          int m = grid.length, n = grid[0].length, count = 0;
          parent = new int[m * n];
          for (int i = 0; i < m * n; i++) parent[i] = i;
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (grid[r][c] != '1') continue;
                  count++;
                  if (r + 1 < m && grid[r + 1][c] == '1' && union(r * n + c, (r + 1) * n + c)) count--;
                  if (c + 1 < n && grid[r][c + 1] == '1' && union(r * n + c, r * n + c + 1)) count--;
              }
          return count;
      }

      private int find(int x) {
          while (parent[x] != x) x = parent[x] = parent[parent[x]];
          return x;
      }

      private boolean union(int a, int b) {
          int ra = find(a), rb = find(b);
          if (ra == rb) return false;
          parent[ra] = rb;
          return true;
      }''', source=S_),
    A('BFS flood fill', 'On each unvisited land cell, count an island and BFS outward, turning land into water as it is queued.', 'O(m·n)', 'O(min(m, n)) queue', '''
      for each cell == '1':
        count += 1; grid[cell] = '0'; queue = [cell]
        while queue: pop; for 4 neighbours == '1': set '0', push
      return count''', '''
      public int numIslands(char[][] grid) {
          int m = grid.length, n = grid[0].length, count = 0;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (grid[r][c] != '1') continue;
                  count++;
                  grid[r][c] = '0';
                  Deque<int[]> q = new ArrayDeque<>();
                  q.add(new int[]{r, c});
                  while (!q.isEmpty()) {
                      int[] cur = q.poll();
                      for (int[] d : dirs) {
                          int nr = cur[0] + d[0], nc = cur[1] + d[1];
                          if (nr < 0 || nc < 0 || nr >= m || nc >= n || grid[nr][nc] != '1') continue;
                          grid[nr][nc] = '0';
                          q.add(new int[]{nr, nc});
                      }
                  }
              }
          return count;
      }''', source=S_),
    A('DFS flood fill', 'On each land cell, count an island and recursively sink it (set to "0") in all four directions.', 'O(m·n)', 'O(m·n) recursion worst case', '''
      for each cell == '1': count += 1; sink(cell)
      sink(r, c):
        if out of bounds or grid[r][c] != '1': return
        grid[r][c] = '0'; sink 4 neighbours''', '''
      public int numIslands(char[][] grid) {
          int count = 0;
          for (int r = 0; r < grid.length; r++)
              for (int c = 0; c < grid[0].length; c++)
                  if (grid[r][c] == '1') {
                      count++;
                      sink(grid, r, c);
                  }
          return count;
      }

      private void sink(char[][] g, int r, int c) {
          if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != '1') return;
          g[r][c] = '0';
          sink(g, r + 1, c);
          sink(g, r - 1, c);
          sink(g, r, c + 1);
          sink(g, r, c - 1);
      }''', source=S_, optimal=True),
  ],
  ['Mark cells visited when you push them (BFS), not when you pop, or they get queued many times.', 'Diagonals do not connect.'])
T('number-of-islands', [('new C().numIslands(cg("11110","11010","11000","00000"))', '1'), ('new C().numIslands(cg("11000","11000","00100","00011"))', '3'), ('new C().numIslands(cg("0"))', '0'), ('new C().numIslands(cg("101","010","101"))', '5')])

g = [list(r) for r in ['11000', '11000', '00100', '00011']]
S = Steps(); count = 0; seen = {}
S.add('Scan the grid. Every time we hit land we have not seen, that is a new island.', grid(g))
for r in range(4):
    for c in range(5):
        if g[r][c] == '1' and (r, c) not in seen:
            count += 1; stack = [(r, c)]; cells = []
            while stack:
                a, b = stack.pop()
                if a < 0 or b < 0 or a >= 4 or b >= 5 or g[a][b] != '1' or (a, b) in seen: continue
                seen[(a, b)] = count; cells.append((a, b))
                stack += [(a + d[0], b + d[1]) for d in D4]
            marks = {p: 'done' for p in seen}; marks.update({p: 'active' for p in cells})
            S.add(f'Land at ({r},{c}) is new: island #{count}. Flood fill sinks its {len(cells)} cell(s).', grid(g, marks), islands=count)
S.add(f'Scan finished: {count} islands.', grid(g, {p: 'found' for p in seen}), islands=count)
save('number-of-islands', 'grid 4×5, three islands', S)

# ---------------------------------------------------------------- Clone Graph
P('clone-graph', ['graph', 'dfs', 'bfs', 'hash-table'],
  """Given a reference to one node of a connected undirected graph, return a deep copy of the whole graph. Each node has a value (1..n, unique) and a list of neighbours.""",
  [('adjList = [[2,4],[1,3],[2,4],[1,3]]', 'a copy with the same structure'), ('adjList = [[]]', '[[]]'), ('adjList = []', '[]')],
  ['0 ≤ nodes ≤ 100', 'No repeated edges or self-loops'],
  ['Graph traversal + old→new map'], 'Keep a map from original node to its copy. The map is both the "visited" set and the way to wire up neighbours, so cycles do not loop forever.',
  [
    A('BFS with a map', 'Copy the start node, then BFS: for each neighbour, create its copy the first time you see it and enqueue it; always add the neighbour copy to the current copy.', 'O(V + E)', 'O(V)', '''
      if node is null: return null
      map[node] = new Node(node.val); queue = [node]
      while queue:
        cur = pop
        for nb in cur.neighbors:
          if nb not in map: map[nb] = new Node(nb.val); push nb
          map[cur].neighbors.add(map[nb])
      return map[node]''', '''
      public Node cloneGraph(Node node) {
          if (node == null) return null;
          Map<Node, Node> copies = new HashMap<>();
          copies.put(node, new Node(node.val));
          Deque<Node> q = new ArrayDeque<>();
          q.add(node);
          while (!q.isEmpty()) {
              Node cur = q.poll();
              for (Node nb : cur.neighbors) {
                  if (!copies.containsKey(nb)) {
                      copies.put(nb, new Node(nb.val));
                      q.add(nb);
                  }
                  copies.get(cur).neighbors.add(copies.get(nb));
              }
          }
          return copies.get(node);
      }''', source=S_),
    A('DFS with a map', 'clone(node): if already copied, return the copy. Otherwise create the copy, store it BEFORE recursing, then clone each neighbour.', 'O(V + E)', 'O(V)', '''
      clone(node):
        if node in map: return map[node]
        copy = new Node(node.val); map[node] = copy
        for nb in node.neighbors: copy.neighbors.add(clone(nb))
        return copy''', '''
      private final Map<Node, Node> copies = new HashMap<>();

      public Node cloneGraph(Node node) {
          if (node == null) return null;
          if (copies.containsKey(node)) return copies.get(node);
          Node copy = new Node(node.val);
          copies.put(node, copy);
          for (Node nb : node.neighbors) copy.neighbors.add(cloneGraph(nb));
          return copy;
      }''', source=S_, optimal=True),
  ],
  ['Put the copy in the map before visiting neighbours, or a cycle recurses forever.'])
T('clone-graph', [('Node g = graph(new int[][]{{2,4},{1,3},{2,4},{1,3}}); Node c = new C().cloneGraph(g); return (c != g && c.neighbors.get(0) != g.neighbors.get(0)) + " " + H.graphStr(c);', 'true [[2,4],[1,3],[2,4],[1,3]]'), ('H.graphStr(new C().cloneGraph(graph(new int[][]{{}})))', '[[]]'), ('new C().cloneGraph(null)', 'null')])

pos = {1: ('1', 0, 0), 2: ('2', 2, 0), 3: ('3', 2, 2), 4: ('4', 0, 2)}
E = [(1, 2), (2, 3), (3, 4), (4, 1)]
adj = {1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3]}
S = Steps(); copied = []
S.add('Original graph: a square 1–2–3–4. We will copy it with DFS and a map old → copy.', graph(pos, E, label='original'), mp('map old → copy', []))
def clone(u, frm=None):
    if u in copied:
        S.add(f'{u} is already in the map: reuse its copy {u}′ (this is how the cycle ends).', graph(pos, E, {**{x: 'done' for x in copied}, u: 'active'}, edge_marks={(frm, u): 'active'} if frm else None), mp('map old → copy', [(str(x), f"{x}′") for x in copied]))
        return
    copied.append(u)
    S.add(f'Create copy {u}′ and put it in the map before visiting neighbours {adj[u]}.', graph(pos, E, {**{x: 'done' for x in copied}, u: 'active'}, edge_marks={(frm, u): 'active'} if frm else None), mp('map old → copy', [(str(x), f"{x}′") for x in copied], marks={str(u): 'active'}))
    for v in adj[u]: clone(v, u)
clone(1)
S.add('Every node copied and every neighbour list wired to copies. Return 1′.', graph(pos, E, {x: 'found' for x in copied}), mp('map old → copy', [(str(x), f"{x}′") for x in copied]))
save('clone-graph', 'adjList = [[2,4],[1,3],[2,4],[1,3]]', S)

# ---------------------------------------------------------------- Max Area of Island
P('max-area-of-island', ['graph', 'dfs', 'bfs', 'matrix'],
  """Given a binary grid (1 = land), return the area (number of cells) of the largest island, connecting up/down/left/right. Return 0 if there is no land.""",
  [('grid = [[0,0,1,0,0],[0,1,1,1,0],[0,0,1,0,0],[1,1,0,0,0]]', '5'), ('grid = [[0,0,0]]', '0')],
  ['1 ≤ m, n ≤ 50'],
  ['Flood fill returning a count'], 'Same as Number of Islands, but the flood fill returns how many cells it sank. Keep the maximum.',
  [
    A('BFS flood fill', 'On each land cell, BFS the island, counting cells as they are queued.', 'O(m·n)', 'O(m·n)', '''
      for each cell == 1:
        area = 0; grid[cell] = 0; queue = [cell]
        while queue: pop; area += 1; push land neighbours (set to 0)
        best = max(best, area)''', '''
      public int maxAreaOfIsland(int[][] grid) {
          int m = grid.length, n = grid[0].length, best = 0;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (grid[r][c] != 1) continue;
                  int area = 0;
                  grid[r][c] = 0;
                  Deque<int[]> q = new ArrayDeque<>();
                  q.add(new int[]{r, c});
                  while (!q.isEmpty()) {
                      int[] cur = q.poll();
                      area++;
                      for (int[] d : dirs) {
                          int nr = cur[0] + d[0], nc = cur[1] + d[1];
                          if (nr < 0 || nc < 0 || nr >= m || nc >= n || grid[nr][nc] != 1) continue;
                          grid[nr][nc] = 0;
                          q.add(new int[]{nr, nc});
                      }
                  }
                  best = Math.max(best, area);
              }
          return best;
      }''', source=S_),
    A('DFS flood fill', 'area(r, c) = 0 for water or out of bounds; otherwise sink the cell and return 1 + area of the four neighbours.', 'O(m·n)', 'O(m·n) recursion worst case', '''
      area(r, c):
        if out of bounds or grid[r][c] == 0: return 0
        grid[r][c] = 0
        return 1 + area(4 neighbours)
      return max over all cells of area(r, c)''', '''
      public int maxAreaOfIsland(int[][] grid) {
          int best = 0;
          for (int r = 0; r < grid.length; r++)
              for (int c = 0; c < grid[0].length; c++)
                  best = Math.max(best, area(grid, r, c));
          return best;
      }

      private int area(int[][] g, int r, int c) {
          if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] == 0) return 0;
          g[r][c] = 0;
          return 1 + area(g, r + 1, c) + area(g, r - 1, c) + area(g, r, c + 1) + area(g, r, c - 1);
      }''', source=S_, optimal=True),
  ],
  ['Sink before recursing, or two neighbours count each other.'])
T('max-area-of-island', [('new C().maxAreaOfIsland(new int[][]{{0,0,1,0,0},{0,1,1,1,0},{0,0,1,0,0},{1,1,0,0,0}})', '5'), ('new C().maxAreaOfIsland(new int[][]{{0,0,0}})', '0'), ('new C().maxAreaOfIsland(new int[][]{{1,1},{1,0}})', '3')])

g = [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [1, 1, 0, 0, 0]]
S = Steps(); seen = set(); best = 0
S.add('Find every island and measure it; keep the biggest.', grid(g))
for r in range(4):
    for c in range(5):
        if g[r][c] == 1 and (r, c) not in seen:
            stack = [(r, c)]; cells = []
            while stack:
                a, b = stack.pop()
                if a < 0 or b < 0 or a >= 4 or b >= 5 or g[a][b] != 1 or (a, b) in seen: continue
                seen.add((a, b)); cells.append((a, b)); stack += [(a + d[0], b + d[1]) for d in D4]
            best = max(best, len(cells))
            S.add(f'Island from ({r},{c}) has area {len(cells)}. Best so far: {best}.', grid(g, {**{p: 'done' for p in seen}, **{p: 'active' for p in cells}}), area=len(cells), best=best)
S.add(f'Largest island: {best}.', grid(g, {p: 'done' for p in seen}), best=best)
save('max-area-of-island', '4×5 grid', S)

# ---------------------------------------------------------------- Pacific Atlantic Water Flow
P('pacific-atlantic-water-flow', ['graph', 'dfs', 'bfs', 'matrix'],
  """An m×n island has heights. The Pacific touches the top and left edges, the Atlantic the bottom and right edges. Rain flows to a neighbour (4 directions) with height ≤ the current cell. Return all cells from which water can reach both oceans.""",
  [('heights = [[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]', '[[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]'), ('heights = [[1]]', '[[0,0]]')],
  ['1 ≤ m, n ≤ 200'],
  ['Reverse multi-source DFS'], 'Instead of asking "where does this cell drain?", start from each ocean and climb uphill (to neighbours with height ≥ current). The answer is the cells both oceans reach.',
  [
    A('DFS from every cell', 'For each cell, run a DFS downhill and check whether it touches a Pacific edge and an Atlantic edge.', 'O((m·n)²)', 'O(m·n)', '''
      for each cell:
        pac = atl = false; dfs downhill from cell (fresh visited set)
        touching row 0 / col 0 → pac; last row / last col → atl
        if pac and atl: add cell''', '''
      private int m, n;
      private boolean pac, atl;

      public List<List<Integer>> pacificAtlantic(int[][] heights) {
          m = heights.length;
          n = heights[0].length;
          List<List<Integer>> res = new ArrayList<>();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  pac = atl = false;
                  flow(heights, r, c, new boolean[m][n]);
                  if (pac && atl) res.add(List.of(r, c));
              }
          return res;
      }

      private void flow(int[][] h, int r, int c, boolean[][] seen) {
          seen[r][c] = true;
          if (r == 0 || c == 0) pac = true;
          if (r == m - 1 || c == n - 1) atl = true;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int[] d : dirs) {
              int nr = r + d[0], nc = c + d[1];
              if (nr < 0 || nc < 0 || nr >= m || nc >= n || seen[nr][nc] || h[nr][nc] > h[r][c]) continue;
              flow(h, nr, nc, seen);
          }
      }''', source=S_),
    A('Reverse DFS from both oceans', 'DFS from every Pacific edge cell, moving only to neighbours that are at least as high; same for the Atlantic. Return cells marked by both.', 'O(m·n)', 'O(m·n)', '''
      for each top-row and left-col cell: dfs(cell, pac)
      for each bottom-row and right-col cell: dfs(cell, atl)
      dfs(r, c, ocean): ocean[r][c] = true
        for neighbours not in ocean with height >= h[r][c]: dfs
      return cells with pac and atl''', '''
      private int[][] h;

      public List<List<Integer>> pacificAtlantic(int[][] heights) {
          h = heights;
          int m = h.length, n = h[0].length;
          boolean[][] pac = new boolean[m][n], atl = new boolean[m][n];
          for (int r = 0; r < m; r++) {
              climb(r, 0, pac);
              climb(r, n - 1, atl);
          }
          for (int c = 0; c < n; c++) {
              climb(0, c, pac);
              climb(m - 1, c, atl);
          }
          List<List<Integer>> res = new ArrayList<>();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  if (pac[r][c] && atl[r][c]) res.add(List.of(r, c));
          return res;
      }

      private void climb(int r, int c, boolean[][] ocean) {
          if (ocean[r][c]) return;
          ocean[r][c] = true;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int[] d : dirs) {
              int nr = r + d[0], nc = c + d[1];
              if (nr < 0 || nc < 0 || nr >= h.length || nc >= h[0].length) continue;
              if (h[nr][nc] >= h[r][c]) climb(nr, nc, ocean);
          }
      }''', source=S_, optimal=True),
  ],
  ['In the reverse search you move to HIGHER or equal neighbours.', 'Corners touch both oceans directly.'])
T('pacific-atlantic-water-flow', [('new C().pacificAtlantic(new int[][]{{1,2,2,3,5},{3,2,3,4,4},{2,4,5,3,1},{6,7,1,4,5},{5,1,1,2,4}})', '~[[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]'), ('new C().pacificAtlantic(new int[][]{{1}})', '~[[0,0]]'), ('new C().pacificAtlantic(new int[][]{{2,1},{1,2}})', '~[[0,0],[0,1],[1,0],[1,1]]')])

H = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]
def reach(starts):
    seen = set(); stack = list(starts)
    while stack:
        r, c = stack.pop()
        if (r, c) in seen: continue
        seen.add((r, c))
        for dr, dc in D4:
            a, b = r + dr, c + dc
            if 0 <= a < 5 and 0 <= b < 5 and (a, b) not in seen and H[a][b] >= H[r][c]: stack.append((a, b))
    return seen
pac = reach([(r, 0) for r in range(5)] + [(0, c) for c in range(5)])
atl = reach([(r, 4) for r in range(5)] + [(4, c) for c in range(5)])
S = Steps()
S.add('Pacific = top and left edges, Atlantic = bottom and right. Search backwards from each ocean, only stepping uphill (or level).', grid(H))
S.add(f'Cells the Pacific can climb to: {len(pac)}.', grid(H, {p: 'window' for p in pac}, label='reached from Pacific'))
S.add(f'Cells the Atlantic can climb to: {len(atl)}.', grid(H, {p: 'active' for p in atl}, label='reached from Atlantic'))
both = sorted(pac & atl)
S.add(f'Answer: the {len(both)} cells in both sets.', grid(H, {p: 'found' for p in both}), text('result', [list(p) for p in both]))
save('pacific-atlantic-water-flow', '5×5 heights', S)

# ---------------------------------------------------------------- Surrounded Regions
P('surrounded-regions', ['graph', 'dfs', 'bfs', 'matrix'],
  """Given a board of 'X' and 'O', capture every region of 'O's that is fully surrounded by 'X' by flipping it to 'X'. A region touching the border cannot be captured. Modify the board in place.""",
  [('board = ["XXXX","XOOX","XXOX","XOXX"]', '["XXXX","XXXX","XXXX","XOXX"]'), ('board = ["X"]', '["X"]')],
  ['1 ≤ m, n ≤ 200'],
  ['Flood fill from the border'], 'The O\'s that survive are exactly those connected to a border O. Mark them first; flip everything else.',
  [
    A('Check each region', 'For every unvisited O region, BFS it and note whether any cell is on the border. If not, flip the region.', 'O(m·n)', 'O(m·n)', '''
      for each unvisited 'O':
        BFS the region, collecting cells; border = any cell on the edge
        if not border: flip all collected cells to 'X\'''', '''
      public void solve(char[][] board) {
          int m = board.length, n = board[0].length;
          boolean[][] seen = new boolean[m][n];
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (board[r][c] != 'O' || seen[r][c]) continue;
                  List<int[]> region = new ArrayList<>();
                  boolean border = false;
                  Deque<int[]> q = new ArrayDeque<>();
                  q.add(new int[]{r, c});
                  seen[r][c] = true;
                  while (!q.isEmpty()) {
                      int[] cur = q.poll();
                      region.add(cur);
                      if (cur[0] == 0 || cur[1] == 0 || cur[0] == m - 1 || cur[1] == n - 1) border = true;
                      for (int[] d : dirs) {
                          int nr = cur[0] + d[0], nc = cur[1] + d[1];
                          if (nr < 0 || nc < 0 || nr >= m || nc >= n || seen[nr][nc] || board[nr][nc] != 'O') continue;
                          seen[nr][nc] = true;
                          q.add(new int[]{nr, nc});
                      }
                  }
                  if (!border) for (int[] p : region) board[p[0]][p[1]] = 'X';
              }
      }''', source=S_),
    A('Mark safe cells from the border', 'DFS from every border O, turning it into a temporary "T". Then flip remaining O → X and T → O.', 'O(m·n)', 'O(m·n) recursion worst case', '''
      for each border cell == 'O': mark(cell)      // O → T, spreads
      for each cell: 'O' → 'X', 'T' → 'O\'''', '''
      public void solve(char[][] board) {
          int m = board.length, n = board[0].length;
          for (int r = 0; r < m; r++) {
              mark(board, r, 0);
              mark(board, r, n - 1);
          }
          for (int c = 0; c < n; c++) {
              mark(board, 0, c);
              mark(board, m - 1, c);
          }
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  board[r][c] = board[r][c] == 'T' ? 'O' : 'X';
      }

      private void mark(char[][] b, int r, int c) {
          if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != 'O') return;
          b[r][c] = 'T';
          mark(b, r + 1, c);
          mark(b, r - 1, c);
          mark(b, r, c + 1);
          mark(b, r, c - 1);
      }''', source=S_, optimal=True),
  ],
  ['Do not flip while you are still discovering which cells are safe.'])
SR = 'C s = new C(); s.solve(b); List<String> r = new ArrayList<>(); for (char[] x : b) r.add(new String(x)); return r;'
T('surrounded-regions', [('char[][] b = cg("XXXX","XOOX","XXOX","XOXX"); ' + SR, '[XXXX,XXXX,XXXX,XOXX]'), ('char[][] b = cg("X"); ' + SR, '[X]'), ('char[][] b = cg("OOO","OXO","OOO"); ' + SR, '[OOO,OXO,OOO]'), ('char[][] b = cg("XXXXX","XOXOX","XXOXX","XXXXX"); ' + SR, '[XXXXX,XXXXX,XXXXX,XXXXX]')])

b = [list(r) for r in ['XXXX', 'XOOX', 'XXOX', 'XOXX']]
S = Steps()
S.add('Only O regions touching the border survive. Start from the border O cells.', grid(b))
S.add('Border O at (3,1): mark it safe. It has no O neighbours.', grid(b, {(3, 1): 'good'}))
S.add('The other O\'s (middle) were never reached from the border: they are surrounded.', grid(b, {(3, 1): 'good', (1, 1): 'bad', (1, 2): 'bad', (2, 2): 'bad'}))
for p in [(1, 1), (1, 2), (2, 2)]: b[p[0]][p[1]] = 'X'
S.add('Flip the surrounded O\'s to X; restore the safe ones.', grid(b, {(3, 1): 'good', (1, 1): 'done', (1, 2): 'done', (2, 2): 'done'}))
save('surrounded-regions', 'board 4×4', S)

# ---------------------------------------------------------------- Rotting Oranges
P('rotting-oranges', ['graph', 'bfs', 'matrix'],
  """In a grid, 0 = empty, 1 = fresh orange, 2 = rotten orange. Every minute, fresh oranges next to (4 directions) a rotten one become rotten. Return the minutes until no fresh orange is left, or −1 if that never happens.""",
  [('grid = [[2,1,1],[1,1,0],[0,1,1]]', '4'), ('grid = [[2,1,1],[0,1,1],[1,0,1]]', '-1'), ('grid = [[0,2]]', '0')],
  ['1 ≤ m, n ≤ 10'],
  ['Multi-source BFS'], 'Put every rotten orange in the queue at once and BFS level by level; each level is one minute.',
  [
    A('Simulate minute by minute', 'Each minute, scan the grid and rot every fresh orange next to a rotten one (using a copy so new rot does not spread in the same minute). Stop when nothing changes.', 'O((m·n)²)', 'O(m·n)', '''
      loop:
        next = copy(grid); changed = false
        for each fresh cell with a rotten neighbour in grid: next = 2; changed = true
        if not changed: break
        grid = next; minutes += 1
      return any fresh left ? -1 : minutes''', '''
      public int orangesRotting(int[][] grid) {
          int m = grid.length, n = grid[0].length, minutes = 0;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          while (true) {
              int[][] next = new int[m][];
              for (int r = 0; r < m; r++) next[r] = grid[r].clone();
              boolean changed = false;
              for (int r = 0; r < m; r++)
                  for (int c = 0; c < n; c++) {
                      if (grid[r][c] != 1) continue;
                      for (int[] d : dirs) {
                          int nr = r + d[0], nc = c + d[1];
                          if (nr >= 0 && nc >= 0 && nr < m && nc < n && grid[nr][nc] == 2) {
                              next[r][c] = 2;
                              changed = true;
                              break;
                          }
                      }
                  }
              if (!changed) break;
              grid = next;
              minutes++;
          }
          for (int[] row : grid) for (int v : row) if (v == 1) return -1;
          return minutes;
      }''', source=S_),
    A('Multi-source BFS', 'Queue all rotten oranges and count fresh ones. Process one level per minute, rotting fresh neighbours. If fresh remains at the end, return −1.', 'O(m·n)', 'O(m·n)', '''
      queue = all rotten cells; fresh = count of 1s
      while queue and fresh > 0:
        for each cell in current level:
          for fresh neighbours: set 2, fresh -= 1, push
        minutes += 1
      return fresh == 0 ? minutes : -1''', '''
      public int orangesRotting(int[][] grid) {
          int m = grid.length, n = grid[0].length, fresh = 0, minutes = 0;
          Deque<int[]> q = new ArrayDeque<>();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (grid[r][c] == 2) q.add(new int[]{r, c});
                  else if (grid[r][c] == 1) fresh++;
              }
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          while (!q.isEmpty() && fresh > 0) {
              for (int size = q.size(); size > 0; size--) {
                  int[] cur = q.poll();
                  for (int[] d : dirs) {
                      int nr = cur[0] + d[0], nc = cur[1] + d[1];
                      if (nr < 0 || nc < 0 || nr >= m || nc >= n || grid[nr][nc] != 1) continue;
                      grid[nr][nc] = 2;
                      fresh--;
                      q.add(new int[]{nr, nc});
                  }
              }
              minutes++;
          }
          return fresh == 0 ? minutes : -1;
      }''', source=S_, optimal=True),
  ],
  ['Loop while fresh > 0, or you count one extra minute after the last orange rots.', 'No fresh oranges at the start → 0.'])
T('rotting-oranges', [('new C().orangesRotting(new int[][]{{2,1,1},{1,1,0},{0,1,1}})', '4'), ('new C().orangesRotting(new int[][]{{2,1,1},{0,1,1},{1,0,1}})', '-1'), ('new C().orangesRotting(new int[][]{{0,2}})', '0'), ('new C().orangesRotting(new int[][]{{0}})', '0')])

g = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
S = Steps(); q = [(0, 0)]; minute = 0
S.add('Start: all rotten oranges go in the queue together (minute 0).', grid(g, {(0, 0): 'bad'}), minute=0)
while q:
    nxt = []
    for r, c in q:
        for dr, dc in D4:
            a, b2 = r + dr, c + dc
            if 0 <= a < 3 and 0 <= b2 < 3 and g[a][b2] == 1: g[a][b2] = 2; nxt.append((a, b2))
    if not nxt: break
    minute += 1; q = nxt
    S.add(f'Minute {minute}: {len(nxt)} orange(s) next to rot turn rotten.', grid(g, {**{(r, c): 'muted' for r in range(3) for c in range(3) if g[r][c] == 2}, **{p: 'bad' for p in nxt}}), minute=minute)
S.add(f'No fresh oranges left after {minute} minutes.', grid(g, {(r, c): 'muted' for r in range(3) for c in range(3) if g[r][c] == 2}), minute=minute)
save('rotting-oranges', 'grid = [[2,1,1],[1,1,0],[0,1,1]]', S)

# ---------------------------------------------------------------- Walls and Gates
P('walls-and-gates', ['graph', 'bfs', 'matrix'],
  """A grid has −1 (wall), 0 (gate) and INF = 2147483647 (empty room). Fill each empty room in place with the distance to its nearest gate (4 directions). Rooms that cannot reach a gate stay INF.""",
  [('rooms = [[INF,-1,0,INF],[INF,INF,INF,-1],[INF,-1,INF,-1],[0,-1,INF,INF]]', '[[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]')],
  ['1 ≤ m, n ≤ 250'],
  ['Multi-source BFS'], 'Start a BFS from all gates at once. The first time BFS reaches a room is its shortest distance to any gate.',
  [
    A('BFS from each gate', 'Run a separate BFS from every gate, lowering a room\'s value whenever this gate is closer.', 'O(k · m·n) for k gates', 'O(m·n)', '''
      for each gate:
        BFS; when reaching a room at distance d:
          if d < rooms[cell]: rooms[cell] = d; continue spreading
          else: stop at this cell''', '''
      public void wallsAndGates(int[][] rooms) {
          int m = rooms.length, n = rooms[0].length;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  if (rooms[r][c] != 0) continue;
                  Deque<int[]> q = new ArrayDeque<>();
                  q.add(new int[]{r, c});
                  while (!q.isEmpty()) {
                      int[] cur = q.poll();
                      int d = rooms[cur[0]][cur[1]] + 1;
                      for (int[] dir : dirs) {
                          int nr = cur[0] + dir[0], nc = cur[1] + dir[1];
                          if (nr < 0 || nc < 0 || nr >= m || nc >= n || rooms[nr][nc] <= d) continue;
                          rooms[nr][nc] = d;
                          q.add(new int[]{nr, nc});
                      }
                  }
              }
      }''', source=S_),
    A('Multi-source BFS from all gates', 'Queue every gate. Pop a cell; any neighbour still INF gets distance + 1 and is queued. Each room is set once.', 'O(m·n)', 'O(m·n)', '''
      queue = all gates
      while queue:
        (r, c) = pop
        for neighbours == INF: rooms[nb] = rooms[r][c] + 1; push nb''', '''
      public void wallsAndGates(int[][] rooms) {
          int m = rooms.length, n = rooms[0].length;
          Deque<int[]> q = new ArrayDeque<>();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  if (rooms[r][c] == 0) q.add(new int[]{r, c});
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          while (!q.isEmpty()) {
              int[] cur = q.poll();
              for (int[] d : dirs) {
                  int nr = cur[0] + d[0], nc = cur[1] + d[1];
                  if (nr < 0 || nc < 0 || nr >= m || nc >= n || rooms[nr][nc] != Integer.MAX_VALUE) continue;
                  rooms[nr][nc] = rooms[cur[0]][cur[1]] + 1;
                  q.add(new int[]{nr, nc});
              }
          }
      }''', source=S_, optimal=True),
  ],
  ['Only step into cells that are still INF; walls (−1) and gates (0) are never overwritten.'])
I = 2147483647
T('walls-and-gates', [(f'int[][] g = new int[][]{{{{{I},-1,0,{I}}},{{{I},{I},{I},-1}},{{{I},-1,{I},-1}},{{0,-1,{I},{I}}}}}; new C().wallsAndGates(g); return g;', '[[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]'), (f'int[][] g = new int[][]{{{{-1}}}}; new C().wallsAndGates(g); return g;', '[[-1]]'), (f'int[][] g = new int[][]{{{{{I},-1}},{{-1,0}}}}; new C().wallsAndGates(g); return g;', f'[[{I},-1],[-1,0]]')])

INF = 'INF'
g = [[INF, -1, 0, INF], [INF, INF, INF, -1], [INF, -1, INF, -1], [0, -1, INF, INF]]
S = Steps(); q = [(0, 2), (3, 0)]; d = 0
S.add('Queue both gates (0). BFS outward from all of them together.', grid(g, {p: 'good' for p in q}))
while q:
    nxt = []
    for r, c in q:
        for dr, dc in D4:
            a, b2 = r + dr, c + dc
            if 0 <= a < 4 and 0 <= b2 < 4 and g[a][b2] == INF: g[a][b2] = d + 1; nxt.append((a, b2))
    if not nxt: break
    d += 1; q = nxt
    S.add(f'Distance {d}: rooms first reached at this level get {d}.', grid(g, {p: 'active' for p in nxt}), distance=d)
S.add('Every reachable room now holds its distance to the nearest gate.', grid(g))
save('walls-and-gates', '4×4 rooms, two gates', S)

# ---------------------------------------------------------------- Course Schedule
P('course-schedule', ['graph', 'topological-sort', 'dfs', 'bfs'],
  """There are numCourses courses (0..n−1). prerequisites[i] = [a, b] means you must take b before a. Return true if you can finish every course, i.e. the prerequisite graph has no cycle.""",
  [('numCourses = 2, prerequisites = [[1,0]]', 'true'), ('numCourses = 2, prerequisites = [[1,0],[0,1]]', 'false')],
  ['1 ≤ numCourses ≤ 2000', '0 ≤ prerequisites.length ≤ 5000'],
  ['Cycle detection / topological sort'], 'You can finish all courses exactly when the directed graph b → a has no cycle.',
  [
    A('DFS with three states', 'State 0 = unvisited, 1 = on the current path, 2 = done. Reaching a node in state 1 means a cycle.', 'O(V + E)', 'O(V + E)', '''
      build adj: b -> a
      dfs(u):
        if state[u] == 1: return false        // back edge → cycle
        if state[u] == 2: return true
        state[u] = 1
        for v in adj[u]: if not dfs(v): return false
        state[u] = 2; return true
      return all dfs(u)''', '''
      public boolean canFinish(int numCourses, int[][] prerequisites) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < numCourses; i++) adj.add(new ArrayList<>());
          for (int[] p : prerequisites) adj.get(p[1]).add(p[0]);
          int[] state = new int[numCourses];
          for (int u = 0; u < numCourses; u++) if (!dfs(u, adj, state)) return false;
          return true;
      }

      private boolean dfs(int u, List<List<Integer>> adj, int[] state) {
          if (state[u] == 1) return false;
          if (state[u] == 2) return true;
          state[u] = 1;
          for (int v : adj.get(u)) if (!dfs(v, adj, state)) return false;
          state[u] = 2;
          return true;
      }''', source=S_),
    A("Kahn's algorithm (BFS on in-degrees)", 'Count in-degrees. Queue all courses with in-degree 0; taking one lowers its dependants\' in-degrees. If every course gets taken, there is no cycle.', 'O(V + E)', 'O(V + E)', '''
      build adj b -> a and indeg[a]
      queue = courses with indeg 0; taken = 0
      while queue:
        u = pop; taken += 1
        for v in adj[u]: indeg[v] -= 1; if indeg[v] == 0: push v
      return taken == numCourses''', '''
      public boolean canFinish(int numCourses, int[][] prerequisites) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < numCourses; i++) adj.add(new ArrayList<>());
          int[] indeg = new int[numCourses];
          for (int[] p : prerequisites) {
              adj.get(p[1]).add(p[0]);
              indeg[p[0]]++;
          }
          Deque<Integer> q = new ArrayDeque<>();
          for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.add(i);
          int taken = 0;
          while (!q.isEmpty()) {
              int u = q.poll();
              taken++;
              for (int v : adj.get(u)) if (--indeg[v] == 0) q.add(v);
          }
          return taken == numCourses;
      }''', source=S_, optimal=True),
  ],
  ['[a, b] means b → a (b first). Getting the direction backwards still detects cycles, but matters in Course Schedule II.', 'A "visited" flag alone is not enough for directed graphs: you need "on the current path".'])
T('course-schedule', [('new C().canFinish(2,new int[][]{{1,0}})', 'true'), ('new C().canFinish(2,new int[][]{{1,0},{0,1}})', 'false'), ('new C().canFinish(5,new int[][]{{1,0},{2,1},{3,2},{4,3}})', 'true'), ('new C().canFinish(3,new int[][]{{0,1},{1,2},{2,0}})', 'false'), ('new C().canFinish(1,new int[][]{})', 'true')])

pos = {0: ('0', 0, 1), 1: ('1', 1.5, 0), 2: ('2', 1.5, 2), 3: ('3', 3, 1)}
E = [(0, 1), (0, 2), (1, 3), (2, 3)]
indeg = {0: 0, 1: 1, 2: 1, 3: 2}
S = Steps()
S.add('Prereqs [[1,0],[2,0],[3,1],[3,2]] as edges b → a. In-degree = number of prerequisites left.', graph(pos, E, directed=True, notes={k: f'in {v}' for k, v in indeg.items()}))
q = [0]; taken = []
while q:
    u = q.pop(0); taken.append(u); fired = []
    for a, b2 in E:
        if a == u:
            indeg[b2] -= 1
            if indeg[b2] == 0: q.append(b2); fired.append(b2)
    S.add(f'Take course {u}. Its dependants lose a prerequisite' + (f'; {fired} now have none and join the queue.' if fired else '.'), graph(pos, E, {**{x: 'done' for x in taken}, u: 'active', **{x: 'window' for x in q}}, edge_marks={(u, b2): 'active' for a, b2 in E if a == u}, notes={k: f'in {v}' for k, v in indeg.items()}, directed=True), st('queue', q), taken=len(taken))
S.add('All 4 courses taken: no cycle, return true.', graph(pos, E, {x: 'found' for x in taken}, directed=True), taken=4)
save('course-schedule', 'numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]', S)

# ---------------------------------------------------------------- Course Schedule II
P('course-schedule-ii', ['graph', 'topological-sort', 'dfs', 'bfs'],
  """Same setup as Course Schedule. Return one valid order in which to take all courses, or an empty array if it is impossible.""",
  [('numCourses = 2, prerequisites = [[1,0]]', '[0,1]'), ('numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]', '[0,1,2,3] or [0,2,1,3]'), ('numCourses = 1, prerequisites = []', '[0]')],
  ['1 ≤ numCourses ≤ 2000'],
  ['Topological sort'], 'Kahn\'s algorithm already takes courses in a valid order; record that order. If fewer than n are taken, there is a cycle.',
  [
    A('DFS post-order', 'Three-state DFS. When a course finishes (all its dependants done), push it; the reversed finish order is a valid schedule.', 'O(V + E)', 'O(V + E)', '''
      dfs(u): state 1; for v in adj[u]: if state 1 → cycle; if 0 → dfs(v)
              state 2; order.add(u)
      run dfs from every unvisited course
      return cycle ? [] : reverse(order)''', '''
      private boolean cycle;

      public int[] findOrder(int numCourses, int[][] prerequisites) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < numCourses; i++) adj.add(new ArrayList<>());
          for (int[] p : prerequisites) adj.get(p[1]).add(p[0]);
          int[] state = new int[numCourses];
          List<Integer> order = new ArrayList<>();
          for (int u = 0; u < numCourses && !cycle; u++) if (state[u] == 0) dfs(u, adj, state, order);
          if (cycle) return new int[0];
          int[] res = new int[numCourses];
          for (int i = 0; i < numCourses; i++) res[i] = order.get(numCourses - 1 - i);
          return res;
      }

      private void dfs(int u, List<List<Integer>> adj, int[] state, List<Integer> order) {
          state[u] = 1;
          for (int v : adj.get(u)) {
              if (state[v] == 1) { cycle = true; return; }
              if (state[v] == 0) dfs(v, adj, state, order);
              if (cycle) return;
          }
          state[u] = 2;
          order.add(u);
      }''', source=S_),
    A("Kahn's algorithm", 'BFS over in-degree-0 courses, appending each to the order as it is taken.', 'O(V + E)', 'O(V + E)', '''
      queue = courses with indeg 0
      while queue: u = pop; order.add(u); for v in adj[u]: if --indeg[v] == 0: push v
      return len(order) == n ? order : []''', '''
      public int[] findOrder(int numCourses, int[][] prerequisites) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < numCourses; i++) adj.add(new ArrayList<>());
          int[] indeg = new int[numCourses];
          for (int[] p : prerequisites) {
              adj.get(p[1]).add(p[0]);
              indeg[p[0]]++;
          }
          Deque<Integer> q = new ArrayDeque<>();
          for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.add(i);
          int[] order = new int[numCourses];
          int k = 0;
          while (!q.isEmpty()) {
              int u = q.poll();
              order[k++] = u;
              for (int v : adj.get(u)) if (--indeg[v] == 0) q.add(v);
          }
          return k == numCourses ? order : new int[0];
      }''', source=S_, optimal=True),
  ],
  ['Return an EMPTY array on a cycle, not a partial order.', 'Edge direction matters here: b must come before a.'])
CHK = 'int n = {n}; int[][] pr = new int[][]{pr}; int[] o = new C().findOrder(n, pr); if (o.length != n) return "len " + o.length; int[] pos = new int[n]; for (int i = 0; i < n; i++) pos[o[i]] = i; for (int[] p : pr) if (pos[p[1]] > pos[p[0]]) return "bad"; return "ok";'
T('course-schedule-ii', [(CHK.format(n=2, pr='{{1,0}}'), 'ok'), (CHK.format(n=4, pr='{{1,0},{2,0},{3,1},{3,2}}'), 'ok'), (CHK.format(n=1, pr='{}'), 'ok'), ('new C().findOrder(2,new int[][]{{1,0},{0,1}})', '[]'), (CHK.format(n=6, pr='{{5,4},{4,3},{3,2},{2,1},{1,0}}'), 'ok')])

indeg = {0: 0, 1: 1, 2: 1, 3: 2}
S = Steps(); q = [0]; order = []
S.add('Same graph. Courses with no prerequisites go first.', graph(pos, E, directed=True, notes={k: f'in {v}' for k, v in indeg.items()}), st('queue', q), text('order', order))
while q:
    u = q.pop(0); order.append(u)
    for a, b2 in E:
        if a == u:
            indeg[b2] -= 1
            if indeg[b2] == 0: q.append(b2)
    S.add(f'Take {u}; append it to the order.', graph(pos, E, {**{x: 'done' for x in order}, u: 'active'}, directed=True, notes={k: f'in {v}' for k, v in indeg.items()}), st('queue', q), text('order', order))
S.add(f'All courses placed: {order}.', graph(pos, E, {x: 'found' for x in order}, directed=True), text('order', order))
save('course-schedule-ii', 'numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]', S)

# ---------------------------------------------------------------- Redundant Connection
P('redundant-connection', ['graph', 'union-find'],
  """A tree with n nodes (1..n) had one extra edge added. Given the edge list, return an edge that can be removed so the rest is a tree. If several answers exist, return the one that appears last in the input.""",
  [('edges = [[1,2],[1,3],[2,3]]', '[2,3]'), ('edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]', '[1,4]')],
  ['3 ≤ n ≤ 1000', 'No repeated edges'],
  ['Union-Find'], 'Add edges one at a time. The first edge whose two ends are already connected closes the cycle; that is the answer (and it is the last cycle edge in input order).',
  [
    A('DFS before each edge', 'Before adding edge (u, v), DFS from u in the graph built so far. If v is reachable, this edge is redundant.', 'O(n²)', 'O(n)', '''
      for (u, v) in edges:
        if u and v both in graph and dfs(u) reaches v: return [u, v]
        add edge u-v''', '''
      public int[] findRedundantConnection(int[][] edges) {
          int n = edges.length;
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
          for (int[] e : edges) {
              if (reach(adj, e[0], e[1], new boolean[n + 1])) return e;
              adj.get(e[0]).add(e[1]);
              adj.get(e[1]).add(e[0]);
          }
          return new int[0];
      }

      private boolean reach(List<List<Integer>> adj, int u, int target, boolean[] seen) {
          if (u == target) return true;
          seen[u] = true;
          for (int v : adj.get(u)) if (!seen[v] && reach(adj, v, target, seen)) return true;
          return false;
      }''', source=S_),
    A('Union-Find', 'For each edge, find the roots of both ends. Same root → they were already connected → return this edge. Otherwise union them.', 'O(n · α(n))', 'O(n)', '''
      parent[i] = i
      for (u, v) in edges:
        if find(u) == find(v): return [u, v]
        union(u, v)''', '''
      private int[] parent, rank;

      public int[] findRedundantConnection(int[][] edges) {
          int n = edges.length;
          parent = new int[n + 1];
          rank = new int[n + 1];
          for (int i = 0; i <= n; i++) parent[i] = i;
          for (int[] e : edges) if (!union(e[0], e[1])) return e;
          return new int[0];
      }

      private int find(int x) {
          while (parent[x] != x) x = parent[x] = parent[parent[x]];
          return x;
      }

      private boolean union(int a, int b) {
          int ra = find(a), rb = find(b);
          if (ra == rb) return false;
          if (rank[ra] < rank[rb]) { int t = ra; ra = rb; rb = t; }
          parent[rb] = ra;
          if (rank[ra] == rank[rb]) rank[ra]++;
          return true;
      }''', source=S_, optimal=True),
  ],
  ['Nodes are 1-indexed: size the parent array n + 1.', 'Path compression + union by rank make find nearly O(1).'])
T('redundant-connection', [('new C().findRedundantConnection(new int[][]{{1,2},{1,3},{2,3}})', '[2,3]'), ('new C().findRedundantConnection(new int[][]{{1,2},{2,3},{3,4},{1,4},{1,5}})', '[1,4]'), ('new C().findRedundantConnection(new int[][]{{3,4},{1,2},{2,4},{3,5},{2,5}})', '[2,5]')])

pos = {1: ('1', 0, 0), 2: ('2', 2, 0), 3: ('3', 2, 2), 4: ('4', 0, 2), 5: ('5', -1.5, 1)}
edges = [(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]
parent = {i: i for i in range(1, 6)}
def find(x):
    while parent[x] != x: x = parent[x]
    return x
S = Steps(); added = []
S.add('Add edges one by one. Union-Find tracks which nodes are already connected.', graph(pos, []), mp('parent', [(str(k), str(v)) for k, v in parent.items()]))
for u, v in edges:
    ru, rv = find(u), find(v)
    if ru == rv:
        S.add(f'Edge {u}–{v}: both ends already have root {ru}. Adding it would make a cycle → answer [{u},{v}].', graph(pos, added + [(u, v)], {u: 'bad', v: 'bad'}, edge_marks={(u, v): 'bad'}), mp('parent', [(str(k), str(x)) for k, x in parent.items()]))
        break
    parent[ru] = rv; added.append((u, v))
    S.add(f'Edge {u}–{v}: roots {ru} and {rv} differ. Union them.', graph(pos, added, {u: 'active', v: 'active'}, edge_marks={(u, v): 'active'}), mp('parent', [(str(k), str(x)) for k, x in parent.items()], marks={str(ru): 'active'}))
save('redundant-connection', 'edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]', S)

# ---------------------------------------------------------------- Number of Connected Components
P('number-of-connected-components-in-an-undirected-graph', ['graph', 'union-find', 'dfs'],
  """Given n nodes labelled 0..n−1 and a list of undirected edges, return the number of connected components.""",
  [('n = 5, edges = [[0,1],[1,2],[3,4]]', '2'), ('n = 5, edges = [[0,1],[1,2],[2,3],[3,4]]', '1')],
  ['1 ≤ n ≤ 2000', 'No repeated edges'],
  ['Union-Find', 'DFS'], 'Start with n components. Every edge that joins two different components reduces the count by one.',
  [
    A('DFS from each unvisited node', 'Build an adjacency list. Each DFS started from an unvisited node marks one whole component.', 'O(V + E)', 'O(V + E)', '''
      for u in 0..n-1:
        if not seen[u]: count += 1; dfs(u) marking everything reachable
      return count''', '''
      public int countComponents(int n, int[][] edges) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
          for (int[] e : edges) {
              adj.get(e[0]).add(e[1]);
              adj.get(e[1]).add(e[0]);
          }
          boolean[] seen = new boolean[n];
          int count = 0;
          for (int u = 0; u < n; u++)
              if (!seen[u]) {
                  count++;
                  dfs(u, adj, seen);
              }
          return count;
      }

      private void dfs(int u, List<List<Integer>> adj, boolean[] seen) {
          seen[u] = true;
          for (int v : adj.get(u)) if (!seen[v]) dfs(v, adj, seen);
      }''', source=S_),
    A('Union-Find', 'count = n; for each edge, if union succeeds (different roots), count −= 1.', 'O(E · α(n))', 'O(n)', '''
      parent[i] = i; count = n
      for (a, b) in edges: if union(a, b): count -= 1
      return count''', '''
      private int[] parent;

      public int countComponents(int n, int[][] edges) {
          parent = new int[n];
          for (int i = 0; i < n; i++) parent[i] = i;
          int count = n;
          for (int[] e : edges) {
              int a = find(e[0]), b = find(e[1]);
              if (a != b) {
                  parent[a] = b;
                  count--;
              }
          }
          return count;
      }

      private int find(int x) {
          while (parent[x] != x) x = parent[x] = parent[parent[x]];
          return x;
      }''', source=S_, optimal=True),
  ],
  ['Isolated nodes (no edges) each count as a component.'])
T('number-of-connected-components-in-an-undirected-graph', [('new C().countComponents(5,new int[][]{{0,1},{1,2},{3,4}})', '2'), ('new C().countComponents(5,new int[][]{{0,1},{1,2},{2,3},{3,4}})', '1'), ('new C().countComponents(4,new int[][]{})', '4'), ('new C().countComponents(4,new int[][]{{0,1},{1,0},{2,3}})', '2')])

pos = {0: ('0', 0, 0), 1: ('1', 1.5, 0), 2: ('2', 0.75, 1.3), 3: ('3', 3, 0), 4: ('4', 3, 1.3)}
edges = [(0, 1), (1, 2), (3, 4)]
parent = list(range(5)); count = 5
def find(x):
    while parent[x] != x: x = parent[x]
    return x
S = Steps(); added = []
S.add('Start: 5 nodes, 5 separate components.', graph(pos, []), count=5)
for a, b2 in edges:
    ra, rb = find(a), find(b2)
    parent[ra] = rb; count -= 1; added.append((a, b2))
    S.add(f'Edge {a}–{b2} joins two different components. Count → {count}.', graph(pos, added, {a: 'active', b2: 'active'}, edge_marks={(a, b2): 'active'}), count=count)
S.add(f'Done: {count} components.', graph(pos, added, {0: 'good', 1: 'good', 2: 'good', 3: 'window', 4: 'window'}), count=count)
save('number-of-connected-components-in-an-undirected-graph', 'n = 5, edges = [[0,1],[1,2],[3,4]]', S)

# ---------------------------------------------------------------- Graph Valid Tree
P('graph-valid-tree', ['graph', 'union-find', 'dfs'],
  """Given n nodes (0..n−1) and a list of undirected edges, return true if the edges form a valid tree: connected and with no cycle.""",
  [('n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]', 'true'), ('n = 5, edges = [[0,1],[1,2],[2,3],[1,3],[1,4]]', 'false')],
  ['1 ≤ n ≤ 2000', 'No repeated edges'],
  ['Union-Find', 'DFS'], 'A tree on n nodes has exactly n − 1 edges. With that many edges, "no cycle" and "connected" are the same thing, so one check is enough.',
  [
    A('DFS with parent', 'If edges ≠ n − 1 return false. DFS from 0, skipping the edge back to the parent; seeing a visited node means a cycle. Finally all nodes must be visited.', 'O(V + E)', 'O(V + E)', '''
      if len(edges) != n - 1: return false
      dfs(u, parent): seen[u] = true
        for v in adj[u]: if v == parent: continue
                         if seen[v] or not dfs(v, u): return false
      return dfs(0, -1) and all seen''', '''
      public boolean validTree(int n, int[][] edges) {
          if (edges.length != n - 1) return false;
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
          for (int[] e : edges) {
              adj.get(e[0]).add(e[1]);
              adj.get(e[1]).add(e[0]);
          }
          boolean[] seen = new boolean[n];
          if (!dfs(0, -1, adj, seen)) return false;
          for (boolean s : seen) if (!s) return false;
          return true;
      }

      private boolean dfs(int u, int parent, List<List<Integer>> adj, boolean[] seen) {
          seen[u] = true;
          for (int v : adj.get(u)) {
              if (v == parent) continue;
              if (seen[v] || !dfs(v, u, adj, seen)) return false;
          }
          return true;
      }''', source=S_),
    A('Edge count + Union-Find', 'Need exactly n − 1 edges, and no edge may join two nodes that are already connected.', 'O(n · α(n))', 'O(n)', '''
      if len(edges) != n - 1: return false
      for (a, b) in edges: if find(a) == find(b): return false; union(a, b)
      return true''', '''
      private int[] parent;

      public boolean validTree(int n, int[][] edges) {
          if (edges.length != n - 1) return false;
          parent = new int[n];
          for (int i = 0; i < n; i++) parent[i] = i;
          for (int[] e : edges) {
              int a = find(e[0]), b = find(e[1]);
              if (a == b) return false;
              parent[a] = b;
          }
          return true;
      }

      private int find(int x) {
          while (parent[x] != x) x = parent[x] = parent[parent[x]];
          return x;
      }''', source=S_, optimal=True),
  ],
  ['n = 1 with no edges is a valid tree.', 'Undirected DFS must ignore the edge straight back to its parent.'])
T('graph-valid-tree', [('new C().validTree(5,new int[][]{{0,1},{0,2},{0,3},{1,4}})', 'true'), ('new C().validTree(5,new int[][]{{0,1},{1,2},{2,3},{1,3},{1,4}})', 'false'), ('new C().validTree(1,new int[][]{})', 'true'), ('new C().validTree(4,new int[][]{{0,1},{2,3}})', 'false'), ('new C().validTree(4,new int[][]{{0,1},{1,2},{2,0}})', 'false')])

pos = {0: ('0', 1.5, 0), 1: ('1', 0, 1.3), 2: ('2', 1.5, 1.3), 3: ('3', 3, 1.3), 4: ('4', 0, 2.6)}
edges = [(0, 1), (0, 2), (0, 3), (1, 4)]
parent = list(range(5))
def find(x):
    while parent[x] != x: x = parent[x]
    return x
S = Steps(); added = []
S.add('5 nodes, 4 edges = n − 1. Now check that no edge closes a cycle.', graph(pos, []), edges=4)
for a, b2 in edges:
    parent[find(a)] = find(b2); added.append((a, b2))
    S.add(f'Edge {a}–{b2} joins two separate pieces. Fine.', graph(pos, added, {a: 'active', b2: 'active'}, edge_marks={(a, b2): 'active'}))
S.add('No cycle and n − 1 edges: it is a tree.', graph(pos, added, {i: 'found' for i in range(5)}))
save('graph-valid-tree', 'n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]', S)

# ---------------------------------------------------------------- Word Ladder
P('word-ladder', ['graph', 'bfs', 'string'],
  """Given beginWord, endWord and a word list, return the number of words in the shortest transformation sequence from beginWord to endWord, changing one letter at a time, where every intermediate word must be in the list. Return 0 if impossible.""",
  [('begin = "hit", end = "cog", wordList = ["hot","dot","dog","lot","log","cog"]', '5 (hit → hot → dot → dog → cog)'), ('same, without "cog"', '0')],
  ['1 ≤ word length ≤ 10', '1 ≤ wordList.length ≤ 5000', 'All words same length, lowercase'],
  ['BFS on an implicit graph'], 'Words are nodes; an edge joins words differing in one letter. Shortest path in an unweighted graph = BFS.',
  [
    A('BFS comparing against every word', 'At each BFS step, scan the whole unused word list for words one letter away.', 'O(n² · L)', 'O(n)', '''
      queue = [begin]; steps = 1; unused = set(list)
      while queue:
        for each word in level:
          if word == end: return steps
          for w in unused: if differs by one letter: remove w, push w
        steps += 1
      return 0''', '''
      public int ladderLength(String beginWord, String endWord, List<String> wordList) {
          Set<String> unused = new HashSet<>(wordList);
          if (!unused.contains(endWord)) return 0;
          Deque<String> q = new ArrayDeque<>();
          q.add(beginWord);
          for (int steps = 1; !q.isEmpty(); steps++) {
              for (int size = q.size(); size > 0; size--) {
                  String w = q.poll();
                  if (w.equals(endWord)) return steps;
                  Iterator<String> it = unused.iterator();
                  while (it.hasNext()) {
                      String x = it.next();
                      if (oneApart(w, x)) {
                          it.remove();
                          q.add(x);
                      }
                  }
              }
          }
          return 0;
      }

      private boolean oneApart(String a, String b) {
          int diff = 0;
          for (int i = 0; i < a.length() && diff < 2; i++) if (a.charAt(i) != b.charAt(i)) diff++;
          return diff == 1;
      }''', source=S_),
    A('BFS trying every letter', 'For each position, try all 26 letters and keep the results that are in the word set.', 'O(n · L² · 26)', 'O(n · L)', '''
      dict = set(list); queue = [begin]; steps = 1
      while queue:
        for each word in level:
          if word == end: return steps
          for i, for ch in a..z:
            next = word with [i] = ch
            if next in dict: dict.remove(next); push next
        steps += 1
      return 0''', '''
      public int ladderLength(String beginWord, String endWord, List<String> wordList) {
          Set<String> dict = new HashSet<>(wordList);
          if (!dict.contains(endWord)) return 0;
          Deque<String> q = new ArrayDeque<>();
          q.add(beginWord);
          for (int steps = 1; !q.isEmpty(); steps++) {
              for (int size = q.size(); size > 0; size--) {
                  String w = q.poll();
                  if (w.equals(endWord)) return steps;
                  char[] cs = w.toCharArray();
                  for (int i = 0; i < cs.length; i++) {
                      char orig = cs[i];
                      for (char ch = 'a'; ch <= 'z'; ch++) {
                          cs[i] = ch;
                          String next = new String(cs);
                          if (dict.remove(next)) q.add(next);
                      }
                      cs[i] = orig;
                  }
              }
          }
          return 0;
      }''', source=S_),
    A('Bidirectional BFS', 'Grow a frontier from both ends, always expanding the smaller one. Stop when a generated word is in the other frontier. Explores far fewer words.', 'O(n · L² · 26), much less in practice', 'O(n · L)', '''
      front = {begin}; back = {end}; dict.remove(end); steps = 1
      while front and back:
        if |front| > |back|: swap
        next = {}
        for w in front, each one-letter change x:
          if x in back: return steps + 1
          if x in dict: dict.remove(x); next.add(x)
        front = next; steps += 1
      return 0''', '''
      public int ladderLength(String beginWord, String endWord, List<String> wordList) {
          Set<String> dict = new HashSet<>(wordList);
          if (!dict.contains(endWord)) return 0;
          dict.remove(endWord);
          dict.remove(beginWord);
          Set<String> front = new HashSet<>(List.of(beginWord)), back = new HashSet<>(List.of(endWord));
          for (int steps = 1; !front.isEmpty() && !back.isEmpty(); steps++) {
              if (front.size() > back.size()) {
                  Set<String> t = front; front = back; back = t;
              }
              Set<String> next = new HashSet<>();
              for (String w : front) {
                  char[] cs = w.toCharArray();
                  for (int i = 0; i < cs.length; i++) {
                      char orig = cs[i];
                      for (char ch = 'a'; ch <= 'z'; ch++) {
                          cs[i] = ch;
                          String x = new String(cs);
                          if (back.contains(x)) return steps + 1;
                          if (dict.remove(x)) next.add(x);
                      }
                      cs[i] = orig;
                  }
              }
              front = next;
          }
          return 0;
      }''', source=S_, optimal=True),
  ],
  ['The answer counts WORDS, so begin alone is 1.', 'If endWord is not in the list, the answer is 0 immediately.', 'Remove words from the set when you queue them, not when you pop them.'])
T('word-ladder', [('new C().ladderLength("hit","cog",ls("hot","dot","dog","lot","log","cog"))', '5'), ('new C().ladderLength("hit","cog",ls("hot","dot","dog","lot","log"))', '0'), ('new C().ladderLength("a","c",ls("a","b","c"))', '2'), ('new C().ladderLength("hot","dog",ls("hot","dog"))', '0')])

pos = {'hit': ('hit', 0, 1), 'hot': ('hot', 1.5, 1), 'dot': ('dot', 3, 0), 'lot': ('lot', 3, 2), 'dog': ('dog', 4.5, 0), 'log': ('log', 4.5, 2), 'cog': ('cog', 6, 1)}
E = [('hit', 'hot'), ('hot', 'dot'), ('hot', 'lot'), ('dot', 'lot'), ('dot', 'dog'), ('lot', 'log'), ('dog', 'log'), ('dog', 'cog'), ('log', 'cog')]
levels = [['hit'], ['hot'], ['dot', 'lot'], ['dog', 'log'], ['cog']]
S = Steps(); seen = []
S.add('Words are nodes; edges join words one letter apart. BFS from "hit" finds the shortest path.', graph(pos, E, {'hit': 'active'}))
for i, lv in enumerate(levels):
    seen += lv
    S.add(f'Level {i + 1}: {", ".join(lv)}.' + (' Reached "cog"!' if 'cog' in lv else ''), graph(pos, E, {**{w: 'done' for w in seen}, **{w: ('found' if w == 'cog' else 'active') for w in lv}}), words=i + 1)
path = ['hit', 'hot', 'dot', 'dog', 'cog']
S.add('Shortest sequence has 5 words: hit → hot → dot → dog → cog.', graph(pos, E, {w: 'found' for w in path}, edge_marks={(path[i], path[i + 1]): 'good' for i in range(4)}), words=5)
save('word-ladder', 'hit → cog', S)
