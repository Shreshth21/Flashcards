import os, sys, heapq
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, grid, graph, save

S_ = 'added'

# ---------------------------------------------------------------- Reconstruct Itinerary
P('reconstruct-itinerary', ['graph', 'dfs', 'eulerian-path'],
  """Given airline tickets [from, to], rebuild the trip that starts at "JFK" and uses every ticket exactly once. If several trips work, return the one that is smallest in lexical order when read as a single string. At least one valid trip exists.""",
  [('tickets = [["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]', '["JFK","MUC","LHR","SFO","SJC"]'), ('tickets = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]', '["JFK","ATL","JFK","SFO","ATL","SFO"]')],
  ['1 ≤ tickets.length ≤ 300', 'Airport codes are 3 uppercase letters'],
  ['Eulerian path (Hierholzer)'], 'Using every edge exactly once is an Eulerian path. Always fly to the smallest destination first; when an airport has no tickets left, it is placed at the END of the route (post-order), which fixes dead ends automatically.',
  [
    A('Backtracking over sorted tickets', 'Sort each airport\'s destinations. DFS trying them in order; if the route gets stuck before using all tickets, undo the last ticket and try the next.', 'O(E^d) worst case', 'O(E)', '''
      sort destinations of each airport
      dfs(airport):
        if len(route) == tickets + 1: return true
        for i, next in adj[airport]:
          remove adj[airport][i]; route.add(next)
          if dfs(next): return true
          route.removeLast(); insert next back at i
        return false''', '''
      public List<String> findItinerary(List<List<String>> tickets) {
          Map<String, List<String>> adj = new HashMap<>();
          for (List<String> t : tickets) adj.computeIfAbsent(t.get(0), k -> new ArrayList<>()).add(t.get(1));
          for (List<String> l : adj.values()) Collections.sort(l);
          List<String> route = new ArrayList<>(List.of("JFK"));
          dfs("JFK", adj, route, tickets.size() + 1);
          return route;
      }

      private boolean dfs(String at, Map<String, List<String>> adj, List<String> route, int target) {
          if (route.size() == target) return true;
          List<String> next = adj.getOrDefault(at, new ArrayList<>());
          for (int i = 0; i < next.size(); i++) {
              String to = next.remove(i);
              route.add(to);
              if (dfs(to, adj, route, target)) return true;
              route.remove(route.size() - 1);
              next.add(i, to);
          }
          return false;
      }''', source=S_),
    A("Hierholzer's algorithm", 'Keep each airport\'s destinations in a min-heap. DFS: while the current airport has tickets, pop the smallest and recurse. After the loop, add the airport to the route. Reverse at the end.', 'O(E log E)', 'O(E)', '''
      adj[from] = min-heap of destinations
      visit(a):
        while adj[a] not empty: visit(adj[a].pop())
        route.add(a)
      visit("JFK"); return reverse(route)''', '''
      private final Map<String, PriorityQueue<String>> adj = new HashMap<>();
      private final LinkedList<String> route = new LinkedList<>();

      public List<String> findItinerary(List<List<String>> tickets) {
          for (List<String> t : tickets) adj.computeIfAbsent(t.get(0), k -> new PriorityQueue<>()).add(t.get(1));
          visit("JFK");
          return route;
      }

      private void visit(String a) {
          PriorityQueue<String> next = adj.get(a);
          while (next != null && !next.isEmpty()) visit(next.poll());
          route.addFirst(a);
      }''', source=S_, optimal=True),
  ],
  ['Greedy "always the smallest" alone can get stuck; adding airports in post-order is what repairs that.', 'Duplicate tickets are allowed: use a heap or list, not a set.'])
T('reconstruct-itinerary', [('new C().findItinerary(lls(sa("MUC","LHR"),sa("JFK","MUC"),sa("SFO","SJC"),sa("LHR","SFO")))', '[JFK,MUC,LHR,SFO,SJC]'), ('new C().findItinerary(lls(sa("JFK","SFO"),sa("JFK","ATL"),sa("SFO","ATL"),sa("ATL","JFK"),sa("ATL","SFO")))', '[JFK,ATL,JFK,SFO,ATL,SFO]'), ('new C().findItinerary(lls(sa("JFK","KUL"),sa("JFK","NRT"),sa("NRT","JFK")))', '[JFK,NRT,JFK,KUL]')])

pos = {'JFK': ('JFK', 0, 0), 'KUL': ('KUL', 2, 1.5), 'NRT': ('NRT', 2, -1)}
E = [('JFK', 'KUL'), ('JFK', 'NRT'), ('NRT', 'JFK')]
S = Steps()
S.add('Tickets JFK→KUL, JFK→NRT, NRT→JFK. Always try the smallest destination first.', graph(pos, E, {'JFK': 'active'}, directed=True), text('route (built backwards)', []))
S.add('From JFK the smallest is KUL. Fly there.', graph(pos, E, {'KUL': 'active'}, edge_marks={('JFK', 'KUL'): 'done'}, directed=True), text('route (built backwards)', []))
S.add('KUL has no tickets left: it must be the END of the trip. Add it.', graph(pos, E, {'KUL': 'found'}, edge_marks={('JFK', 'KUL'): 'done'}, directed=True), text('route (built backwards)', ['KUL']))
S.add('Back at JFK, one ticket left: JFK → NRT.', graph(pos, E, {'KUL': 'found', 'NRT': 'active'}, edge_marks={('JFK', 'KUL'): 'done', ('JFK', 'NRT'): 'done'}, directed=True), text('route (built backwards)', ['KUL']))
S.add('NRT → JFK. Now JFK has no tickets: add JFK.', graph(pos, E, {'KUL': 'found', 'JFK': 'found'}, edge_marks={e: 'done' for e in E}, directed=True), text('route (built backwards)', ['KUL', 'JFK']))
S.add('Unwind: add NRT, then the starting JFK.', graph(pos, E, {k: 'found' for k in pos}, edge_marks={e: 'done' for e in E}, directed=True), text('route (built backwards)', ['KUL', 'JFK', 'NRT', 'JFK']))
S.add('Reverse: JFK → NRT → JFK → KUL. Every ticket used once.', graph(pos, E, {k: 'found' for k in pos}, edge_marks={e: 'good' for e in E}, directed=True), text('route', ['JFK', 'NRT', 'JFK', 'KUL']))
save('reconstruct-itinerary', 'tickets = [[JFK,KUL],[JFK,NRT],[NRT,JFK]]', S)

# ---------------------------------------------------------------- Min Cost to Connect All Points
P('min-cost-to-connect-all-points', ['graph', 'minimum-spanning-tree', 'heap'],
  """Given points on a 2D plane, the cost to connect two points is their Manhattan distance |x1 − x2| + |y1 − y2|. Return the minimum total cost so that every point is connected (directly or indirectly).""",
  [('points = [[0,0],[2,2],[3,10],[5,2],[7,0]]', '20'), ('points = [[3,12],[-2,5],[-4,1]]', '18')],
  ['1 ≤ points.length ≤ 1000', 'Coordinates within ±10⁶, all distinct'],
  ['Minimum spanning tree'], 'This is a minimum spanning tree on a complete graph. Prim\'s algorithm grows the tree one cheapest point at a time.',
  [
    A("Kruskal's algorithm", 'Build all n² edges, sort by cost, and add each edge whose ends are in different Union-Find sets until n − 1 edges are used.', 'O(n² log n)', 'O(n²)', '''
      edges = all pairs (cost, i, j); sort
      for (cost, i, j) in edges:
        if union(i, j): total += cost; used += 1; if used == n-1: break
      return total''', '''
      private int[] parent;

      public int minCostConnectPoints(int[][] points) {
          int n = points.length;
          List<int[]> edges = new ArrayList<>();
          for (int i = 0; i < n; i++)
              for (int j = i + 1; j < n; j++)
                  edges.add(new int[]{Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]), i, j});
          edges.sort((a, b) -> a[0] - b[0]);
          parent = new int[n];
          for (int i = 0; i < n; i++) parent[i] = i;
          int total = 0, used = 0;
          for (int[] e : edges) {
              if (used == n - 1) break;
              int a = find(e[1]), b = find(e[2]);
              if (a == b) continue;
              parent[a] = b;
              total += e[0];
              used++;
          }
          return total;
      }

      private int find(int x) {
          while (parent[x] != x) x = parent[x] = parent[parent[x]];
          return x;
      }''', source=S_),
    A("Prim's with a min-heap", 'Start from point 0. Heap holds (cost, point). Pop the cheapest point not yet in the tree, add its cost, and push its distance to every point not in the tree.', 'O(n² log n)', 'O(n²)', '''
      heap = [(0, 0)]; inTree = {}
      while len(inTree) < n:
        (cost, i) = pop
        if i in inTree: continue
        inTree.add(i); total += cost
        for j not in inTree: push (dist(i, j), j)
      return total''', '''
      public int minCostConnectPoints(int[][] points) {
          int n = points.length, total = 0, count = 0;
          boolean[] inTree = new boolean[n];
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] - b[0]);
          heap.add(new int[]{0, 0});
          while (count < n) {
              int[] top = heap.poll();
              int i = top[1];
              if (inTree[i]) continue;
              inTree[i] = true;
              total += top[0];
              count++;
              for (int j = 0; j < n; j++)
                  if (!inTree[j]) heap.add(new int[]{Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]), j});
          }
          return total;
      }''', source=S_),
    A("Prim's with an array (dense graph)", 'Keep dist[j] = cheapest edge from the tree to j. Each round, scan for the closest point outside the tree, add it, and relax dist from it. No heap needed on a complete graph.', 'O(n²)', 'O(n)', '''
      dist = [∞] * n; dist[0] = 0
      repeat n times:
        i = point not in tree with smallest dist
        add i; total += dist[i]
        for j not in tree: dist[j] = min(dist[j], cost(i, j))
      return total''', '''
      public int minCostConnectPoints(int[][] points) {
          int n = points.length, total = 0;
          int[] dist = new int[n];
          Arrays.fill(dist, Integer.MAX_VALUE);
          dist[0] = 0;
          boolean[] inTree = new boolean[n];
          for (int round = 0; round < n; round++) {
              int i = -1;
              for (int j = 0; j < n; j++) if (!inTree[j] && (i == -1 || dist[j] < dist[i])) i = j;
              inTree[i] = true;
              total += dist[i];
              for (int j = 0; j < n; j++) {
                  if (inTree[j]) continue;
                  int cost = Math.abs(points[i][0] - points[j][0]) + Math.abs(points[i][1] - points[j][1]);
                  if (cost < dist[j]) dist[j] = cost;
              }
          }
          return total;
      }''', source=S_, optimal=True),
  ],
  ['With every pair connected, E ≈ n²/2, so the plain O(n²) Prim beats heap versions.', 'One point → cost 0.'])
T('min-cost-to-connect-all-points', [('new C().minCostConnectPoints(new int[][]{{0,0},{2,2},{3,10},{5,2},{7,0}})', '20'), ('new C().minCostConnectPoints(new int[][]{{3,12},{-2,5},{-4,1}})', '18'), ('new C().minCostConnectPoints(new int[][]{{0,0}})', '0'), ('new C().minCostConnectPoints(new int[][]{{0,0},{1,1},{1,0},{-1,1}})', '4')])

pts = [(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]
pos = {i: (f'{i}', p[0] / 1.6, -p[1] / 2.2) for i, p in enumerate(pts)}
cost = lambda i, j: abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
dist = [10 ** 9] * 5; dist[0] = 0; par = [None] * 5; tree = []; total = 0; E = []
S = Steps()
S.add('Points (0,0) (2,2) (3,10) (5,2) (7,0). Grow a tree from point 0, always adding the cheapest point to reach.', graph(pos, [], {0: 'active'}, notes={i: f'({p[0]},{p[1]})' for i, p in enumerate(pts)}))
for _ in range(5):
    i = min((j for j in range(5) if j not in tree), key=lambda j: dist[j])
    tree.append(i); total += dist[i]
    if par[i] is not None: E.append((par[i], i, dist[i]))
    for j in range(5):
        if j not in tree and cost(i, j) < dist[j]: dist[j] = cost(i, j); par[j] = i
    S.add(f'Add point {i}' + (f' via edge {par[i]}–{i} (cost {E[-1][2]})' if E and E[-1][1] == i else '') + f'. Total {total}.', graph(pos, E, {**{x: 'done' for x in tree}, i: 'active'}, edge_marks={(E[-1][0], E[-1][1]): 'active'} if E and E[-1][1] == i else None, notes={j: f'd={dist[j]}' for j in range(5) if j not in tree}), total=total)
S.add(f'All points connected. Minimum cost = {total}.', graph(pos, E, {x: 'found' for x in tree}), total=total)
save('min-cost-to-connect-all-points', 'points = [[0,0],[2,2],[3,10],[5,2],[7,0]]', S)

# ---------------------------------------------------------------- Network Delay Time
P('network-delay-time', ['graph', 'shortest-path', 'heap'],
  """A network has n nodes (1..n) and directed travel times times[i] = [u, v, w]. A signal is sent from node k. Return the time for all nodes to receive it, or −1 if some node never does.""",
  [('times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2', '2'), ('times = [[1,2,1]], n = 2, k = 2', '-1')],
  ['1 ≤ k ≤ n ≤ 100', '0 ≤ w ≤ 100'],
  ["Dijkstra's algorithm"], 'Shortest times from one source with non-negative weights: Dijkstra. The answer is the largest of those shortest times.',
  [
    A('Bellman-Ford', 'Relax every edge n − 1 times; after that, dist holds shortest times.', 'O(n · E)', 'O(n)', '''
      dist = [∞] * (n+1); dist[k] = 0
      repeat n - 1 times:
        for (u, v, w) in times: if dist[u] + w < dist[v]: dist[v] = dist[u] + w
      ans = max(dist[1..n]); return ans == ∞ ? -1 : ans''', '''
      public int networkDelayTime(int[][] times, int n, int k) {
          int INF = Integer.MAX_VALUE;
          int[] dist = new int[n + 1];
          Arrays.fill(dist, INF);
          dist[k] = 0;
          for (int round = 1; round < n; round++)
              for (int[] t : times)
                  if (dist[t[0]] != INF && dist[t[0]] + t[2] < dist[t[1]]) dist[t[1]] = dist[t[0]] + t[2];
          int ans = 0;
          for (int i = 1; i <= n; i++) ans = Math.max(ans, dist[i]);
          return ans == INF ? -1 : ans;
      }''', source=S_),
    A("Dijkstra with a min-heap", 'Heap of (time, node). Pop the earliest; the first pop of a node is final. Push neighbours with time + w.', 'O(E log V)', 'O(V + E)', '''
      heap = [(0, k)]; dist = {}
      while heap:
        (t, u) = pop
        if u in dist: continue
        dist[u] = t
        for (v, w) in adj[u]: if v not in dist: push (t + w, v)
      return len(dist) == n ? max(dist.values) : -1''', '''
      public int networkDelayTime(int[][] times, int n, int k) {
          List<List<int[]>> adj = new ArrayList<>();
          for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
          for (int[] t : times) adj.get(t[0]).add(new int[]{t[1], t[2]});
          int[] dist = new int[n + 1];
          Arrays.fill(dist, -1);
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] - b[0]);
          heap.add(new int[]{0, k});
          int reached = 0, last = 0;
          while (!heap.isEmpty()) {
              int[] top = heap.poll();
              int t = top[0], u = top[1];
              if (dist[u] != -1) continue;
              dist[u] = t;
              reached++;
              last = t;
              for (int[] e : adj.get(u)) if (dist[e[0]] == -1) heap.add(new int[]{t + e[1], e[0]});
          }
          return reached == n ? last : -1;
      }''', source=S_, optimal=True),
  ],
  ['Skip stale heap entries (node already finalised).', 'Nodes are 1-indexed.', 'Heap pops come out in increasing time, so the last finalised time is the answer.'])
T('network-delay-time', [('new C().networkDelayTime(new int[][]{{2,1,1},{2,3,1},{3,4,1}},4,2)', '2'), ('new C().networkDelayTime(new int[][]{{1,2,1}},2,1)', '1'), ('new C().networkDelayTime(new int[][]{{1,2,1}},2,2)', '-1'), ('new C().networkDelayTime(new int[][]{{1,2,1},{2,3,2},{1,3,4}},3,1)', '3')])

pos = {1: ('1', 0, 0), 2: ('2', 2, -1), 3: ('3', 2, 1), 4: ('4', 4, 0)}
E = [(1, 2, 1), (1, 3, 4), (2, 3, 2), (2, 4, 6), (3, 4, 1)]
adj = {u: [(v, w) for a, v, w in E if a == u] for u in pos}
heap = [(0, 1)]; dist = {}; S = Steps()
S.add('Signal starts at node 1 (time 0). Always finalise the node with the smallest known time.', graph(pos, E, {1: 'active'}, directed=True), st('heap (time, node)', ['(0,1)']))
while heap:
    t, u = heapq.heappop(heap)
    if u in dist:
        S.add(f'Pop ({t},{u}): node {u} is already final with time {dist[u]}. Skip the stale entry.', graph(pos, E, {**{x: 'done' for x in dist}, u: 'muted'}, notes={x: f't={dist[x]}' for x in dist}, directed=True), st('heap (time, node)', [f'({a},{b})' for a, b in sorted(heap)])); continue
    dist[u] = t
    for v, w in adj[u]:
        if v not in dist: heapq.heappush(heap, (t + w, v))
    S.add(f'Pop ({t},{u}): node {u} receives the signal at time {t}. Push its neighbours.', graph(pos, E, {**{x: 'done' for x in dist}, u: 'active'}, edge_marks={(u, v): 'active' for v, w in adj[u] if v not in dist}, notes={x: f't={dist[x]}' for x in dist}, directed=True), st('heap (time, node)', [f'({a},{b})' for a, b in sorted(heap)]))
S.add(f'All nodes reached. The last one hears it at time {max(dist.values())}.', graph(pos, E, {x: 'found' for x in dist}, notes={x: f't={dist[x]}' for x in dist}, directed=True), answer=max(dist.values()))
save('network-delay-time', '4 nodes, start k = 1', S)

# ---------------------------------------------------------------- Swim in Rising Water
P('swim-in-rising-water', ['graph', 'heap', 'binary-search', 'matrix'],
  """An n×n grid holds distinct elevations 0..n²−1. At time t, the water level is t and you can swim between adjacent cells (4 directions) if both have elevation ≤ t; swimming takes no time. Return the least time to get from (0,0) to (n−1,n−1).""",
  [('grid = [[0,2],[1,3]]', '3'), ('grid = [[0,1,2,3,4],[24,23,22,21,5],[12,13,14,15,16],[11,17,18,19,20],[10,9,8,7,6]]', '16')],
  ['1 ≤ n ≤ 50', 'Elevations are a permutation of 0..n²−1'],
  ['Dijkstra on "max on path"'], 'The time a path needs is the highest cell on it. Find the path whose highest cell is lowest: Dijkstra where a path\'s cost is max(height), not a sum.',
  [
    A('Binary search on time + BFS', 'For a candidate time t, BFS through cells ≤ t to test if the end is reachable. Binary search the smallest t that works.', 'O(n² log n²)', 'O(n²)', '''
      lo = grid[0][0], hi = n*n - 1
      while lo < hi:
        mid = (lo + hi) / 2
        if canReach(mid): hi = mid else lo = mid + 1
      return lo''', '''
      public int swimInWater(int[][] grid) {
          int n = grid.length, lo = Math.max(grid[0][0], grid[n - 1][n - 1]), hi = n * n - 1;
          while (lo < hi) {
              int mid = (lo + hi) / 2;
              if (canReach(grid, mid)) hi = mid;
              else lo = mid + 1;
          }
          return lo;
      }

      private boolean canReach(int[][] g, int t) {
          int n = g.length;
          boolean[][] seen = new boolean[n][n];
          Deque<int[]> q = new ArrayDeque<>();
          q.add(new int[]{0, 0});
          seen[0][0] = true;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          while (!q.isEmpty()) {
              int[] cur = q.poll();
              if (cur[0] == n - 1 && cur[1] == n - 1) return true;
              for (int[] d : dirs) {
                  int r = cur[0] + d[0], c = cur[1] + d[1];
                  if (r < 0 || c < 0 || r >= n || c >= n || seen[r][c] || g[r][c] > t) continue;
                  seen[r][c] = true;
                  q.add(new int[]{r, c});
              }
          }
          return false;
      }''', source=S_),
    A('Dijkstra (min-heap on max height)', 'Heap of (time, r, c), starting with (grid[0][0], 0, 0). Pop the lowest; stepping to a neighbour costs max(time, its height). The first time the end is popped, that is the answer.', 'O(n² log n)', 'O(n²)', '''
      heap = [(grid[0][0], 0, 0)]; seen = {(0,0)}
      while heap:
        (t, r, c) = pop
        if (r, c) is the end: return t
        for unseen neighbours: mark seen; push (max(t, grid[nr][nc]), nr, nc)''', '''
      public int swimInWater(int[][] grid) {
          int n = grid.length;
          boolean[][] seen = new boolean[n][n];
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] - b[0]);
          heap.add(new int[]{grid[0][0], 0, 0});
          seen[0][0] = true;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          while (!heap.isEmpty()) {
              int[] cur = heap.poll();
              int t = cur[0], r = cur[1], c = cur[2];
              if (r == n - 1 && c == n - 1) return t;
              for (int[] d : dirs) {
                  int nr = r + d[0], nc = c + d[1];
                  if (nr < 0 || nc < 0 || nr >= n || nc >= n || seen[nr][nc]) continue;
                  seen[nr][nc] = true;
                  heap.add(new int[]{Math.max(t, grid[nr][nc]), nr, nc});
              }
          }
          return -1;
      }''', source=S_, optimal=True),
  ],
  ['The start cell\'s own height counts (you cannot leave before t ≥ grid[0][0]).', 'Cost is max along the path, not a sum.'])
T('swim-in-rising-water', [('new C().swimInWater(new int[][]{{0,2},{1,3}})', '3'), ('new C().swimInWater(new int[][]{{0,1,2,3,4},{24,23,22,21,5},{12,13,14,15,16},{11,17,18,19,20},{10,9,8,7,6}})', '16'), ('new C().swimInWater(new int[][]{{0}})', '0'), ('new C().swimInWater(new int[][]{{3,2},{0,1}})', '3')])

g = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]
n = 5; heap = [(0, 0, 0)]; seen = {(0, 0)}; done = []; S = Steps(); level = 0
S.add('Water level must reach the highest cell on your path. Dijkstra: always expand the reachable cell with the lowest "level needed".', grid(g, {(0, 0): 'active'}))
while heap:
    t, r, c = heapq.heappop(heap); done.append((r, c))
    if t > level:
        level = t
        S.add(f'Level rises to {t} to reach ({r},{c}).', grid(g, {**{p: 'window' for p in done}, (r, c): 'active'}), level=level)
    if (r, c) == (n - 1, n - 1): break
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        a, b = r + dr, c + dc
        if 0 <= a < n and 0 <= b < n and (a, b) not in seen:
            seen.add((a, b)); heapq.heappush(heap, (max(t, g[a][b]), a, b))
S.add(f'Bottom-right reached. Least time = {level}.', grid(g, {**{p: 'window' for p in done}, (n - 1, n - 1): 'found'}), level=level)
save('swim-in-rising-water', '5×5 spiral grid', S)

# ---------------------------------------------------------------- Alien Dictionary
P('alien-dictionary', ['graph', 'topological-sort', 'string'],
  """You get a list of words sorted in an alien language's alphabetical order. Return a string with the alien letters in a valid order. If the order is invalid (contradictory, or a word comes before its own prefix), return "". Any valid order is accepted.""",
  [('words = ["wrt","wrf","er","ett","rftt"]', '"wertf"'), ('words = ["z","x"]', '"zx"'), ('words = ["z","x","z"]', '"" (cycle)')],
  ['1 ≤ words.length ≤ 100', '1 ≤ words[i].length ≤ 100', 'Lowercase letters'],
  ['Topological sort'], 'Only adjacent words give information: their first differing letter says a < b. Build those edges, then topologically sort all letters.',
  [
    A('DFS post-order', 'Build edges from adjacent words. Three-state DFS over letters; a node on the current path means a cycle. Reverse post-order is the alphabet.', 'O(C) total characters', 'O(1) (26 letters)', '''
      for adjacent (w1, w2):
        if w1 longer and w2 is its prefix: return ""
        first differing position: edge w1[j] -> w2[j]
      dfs(c): state 1; for nb: if state 1 → cycle; if 0 → dfs
              state 2; out.add(c)
      return reverse(out)''', '''
      private final Map<Character, Set<Character>> adj = new HashMap<>();
      private final Map<Character, Integer> state = new HashMap<>();
      private final StringBuilder out = new StringBuilder();

      public String alienOrder(String[] words) {
          for (String w : words) for (char c : w.toCharArray()) adj.putIfAbsent(c, new HashSet<>());
          for (int i = 0; i + 1 < words.length; i++) {
              String a = words[i], b = words[i + 1];
              if (a.length() > b.length() && a.startsWith(b)) return "";
              for (int j = 0; j < Math.min(a.length(), b.length()); j++)
                  if (a.charAt(j) != b.charAt(j)) {
                      adj.get(a.charAt(j)).add(b.charAt(j));
                      break;
                  }
          }
          for (char c : adj.keySet()) if (!dfs(c)) return "";
          return out.reverse().toString();
      }

      private boolean dfs(char c) {
          int s = state.getOrDefault(c, 0);
          if (s == 1) return false;
          if (s == 2) return true;
          state.put(c, 1);
          for (char nb : adj.get(c)) if (!dfs(nb)) return false;
          state.put(c, 2);
          out.append(c);
          return true;
      }''', source=S_),
    A("Kahn's algorithm", 'Same edges, plus in-degrees. Repeatedly take a letter with in-degree 0. If not every letter gets taken, there is a cycle.', 'O(C)', 'O(1) (26 letters)', '''
      build edges and indeg from adjacent words (prefix check → "")
      queue = letters with indeg 0
      while queue: c = pop; out += c; for nb: if --indeg[nb] == 0: push
      return len(out) == letters ? out : ""''', '''
      public String alienOrder(String[] words) {
          Map<Character, Set<Character>> adj = new HashMap<>();
          Map<Character, Integer> indeg = new HashMap<>();
          for (String w : words)
              for (char c : w.toCharArray()) {
                  adj.putIfAbsent(c, new HashSet<>());
                  indeg.putIfAbsent(c, 0);
              }
          for (int i = 0; i + 1 < words.length; i++) {
              String a = words[i], b = words[i + 1];
              if (a.length() > b.length() && a.startsWith(b)) return "";
              for (int j = 0; j < Math.min(a.length(), b.length()); j++) {
                  char x = a.charAt(j), y = b.charAt(j);
                  if (x == y) continue;
                  if (adj.get(x).add(y)) indeg.merge(y, 1, Integer::sum);
                  break;
              }
          }
          Deque<Character> q = new ArrayDeque<>();
          for (char c : indeg.keySet()) if (indeg.get(c) == 0) q.add(c);
          StringBuilder out = new StringBuilder();
          while (!q.isEmpty()) {
              char c = q.poll();
              out.append(c);
              for (char nb : adj.get(c)) if (indeg.merge(nb, -1, Integer::sum) == 0) q.add(nb);
          }
          return out.length() == indeg.size() ? out.toString() : "";
      }''', source=S_, optimal=True),
  ],
  ['Only the FIRST differing letter of adjacent words matters; stop there.', '["abc","ab"] is invalid: a longer word cannot come before its own prefix.', 'Include letters that never appear in any comparison.', 'Do not count a duplicate edge twice in the in-degree.'])
AL = 'String[] w = sa({ws}); String o = new C().alienOrder(w); java.util.Set<Character> all = new java.util.HashSet<>(); for (String x : w) for (char ch : x.toCharArray()) all.add(ch); if (o.length() != all.size()) return "len"; for (int i = 0; i + 1 < w.length; i++) for (int j = 0; j < Math.min(w[i].length(), w[i + 1].length()); j++) if (w[i].charAt(j) != w[i + 1].charAt(j)) {{ if (o.indexOf(w[i].charAt(j)) > o.indexOf(w[i + 1].charAt(j))) return "bad"; break; }} return "ok";'
T('alien-dictionary', [(AL.format(ws='"wrt","wrf","er","ett","rftt"'), 'ok'), (AL.format(ws='"z","x"'), 'ok'), ('new C().alienOrder(sa("z","x","z"))', ''), ('new C().alienOrder(sa("abc","ab"))', ''), (AL.format(ws='"z","z"'), 'ok'), ('new C().alienOrder(sa("wrt","wrf","er","ett","rftt"))', 'wertf')])

pos = {'w': ('w', 0, 0), 'e': ('e', 1.5, 0), 'r': ('r', 3, 0), 't': ('t', 4.5, 0), 'f': ('f', 6, 0)}
pairs = [('wrt', 'wrf', 't', 'f'), ('wrf', 'er', 'w', 'e'), ('er', 'ett', 'r', 't'), ('ett', 'rftt', 'e', 'r')]
S = Steps(); E = []
S.add('Compare each pair of neighbouring words; the first differing letter gives an ordering rule.', graph(pos, [], directed=True), text('words', ['wrt', 'wrf', 'er', 'ett', 'rftt']))
for a, b, x, y in pairs:
    E.append((x, y))
    S.add(f'"{a}" vs "{b}": first difference {x} vs {y}, so {x} comes before {y}.', graph(pos, E, {x: 'active', y: 'active'}, edge_marks={(x, y): 'active'}, directed=True))
indeg = {c: 0 for c in pos}
for x, y in E: indeg[y] += 1
q = [c for c in pos if indeg[c] == 0]; out = []
while q:
    c = q.pop(0); out.append(c)
    for x, y in E:
        if x == c:
            indeg[y] -= 1
            if indeg[y] == 0: q.append(y)
    S.add(f'Kahn: take "{c}" (no letters left before it).', graph(pos, E, {**{z: 'done' for z in out}, c: 'active'}, directed=True), text('order', '"' + ''.join(out) + '"'))
S.add(f'Alphabet: "{"".join(out)}".', graph(pos, E, {z: 'found' for z in out}, directed=True), text('order', '"' + ''.join(out) + '"'))
save('alien-dictionary', 'words = ["wrt","wrf","er","ett","rftt"]', S)

# ---------------------------------------------------------------- Cheapest Flights Within K Stops
P('cheapest-flights-within-k-stops', ['graph', 'shortest-path', 'dynamic-programming', 'bfs'],
  """There are n cities and flights[i] = [from, to, price]. Return the cheapest price from src to dst using at most k stops (so at most k + 1 flights), or −1 if there is no such route.""",
  [('n = 4, flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], src = 0, dst = 3, k = 1', '700'), ('n = 3, flights = [[0,1,100],[1,2,100],[0,2,500]], src = 0, dst = 2, k = 1', '200'), ('same, k = 0', '500')],
  ['1 ≤ n ≤ 100', '0 ≤ k < n', 'No multiple flights between the same pair'],
  ['Bellman-Ford limited to k + 1 rounds'], 'Plain Dijkstra fails because a cheaper path may use too many stops. Bellman-Ford\'s round i finds the cheapest prices using at most i flights, so stop after k + 1 rounds.',
  [
    A('Dijkstra with (cost, city, stops)', 'Heap ordered by cost, state includes stops used. Skip a state if this city was already reached with fewer or equal stops at a lower cost.', 'O(E · k · log(E · k))', 'O(n · k)', '''
      heap = [(0, src, 0)]; bestStops[city] = ∞
      while heap:
        (cost, u, stops) = pop
        if u == dst: return cost
        if stops > k or stops >= bestStops[u]: continue
        bestStops[u] = stops
        for (v, p) in adj[u]: push (cost + p, v, stops + 1)
      return -1''', '''
      public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
          List<List<int[]>> adj = new ArrayList<>();
          for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
          for (int[] f : flights) adj.get(f[0]).add(new int[]{f[1], f[2]});
          int[] bestStops = new int[n];
          Arrays.fill(bestStops, Integer.MAX_VALUE);
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] - b[0]);
          heap.add(new int[]{0, src, 0});
          while (!heap.isEmpty()) {
              int[] cur = heap.poll();
              int cost = cur[0], u = cur[1], stops = cur[2];
              if (u == dst) return cost;
              if (stops > k || stops >= bestStops[u]) continue;
              bestStops[u] = stops;
              for (int[] e : adj.get(u)) heap.add(new int[]{cost + e[1], e[0], stops + 1});
          }
          return -1;
      }''', source=S_),
    A('BFS by number of flights', 'Level i of the BFS = routes with i flights. Keep the cheapest cost to each city; only push a city if this route improves it. Stop after k + 1 levels.', 'O(k · E)', 'O(n + E)', '''
      cost = [∞]; cost[src] = 0; queue = [(src, 0)]
      for level in 0..k:
        for each (u, c) in this level:
          for (v, p) in adj[u]: if c + p < cost[v]: cost[v] = c + p; push (v, c + p)
      return cost[dst] or -1''', '''
      public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
          List<List<int[]>> adj = new ArrayList<>();
          for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
          for (int[] f : flights) adj.get(f[0]).add(new int[]{f[1], f[2]});
          int[] cost = new int[n];
          Arrays.fill(cost, Integer.MAX_VALUE);
          cost[src] = 0;
          Deque<int[]> q = new ArrayDeque<>();
          q.add(new int[]{src, 0});
          for (int level = 0; level <= k && !q.isEmpty(); level++) {
              for (int size = q.size(); size > 0; size--) {
                  int[] cur = q.poll();
                  for (int[] e : adj.get(cur[0])) {
                      int c = cur[1] + e[1];
                      if (c < cost[e[0]]) {
                          cost[e[0]] = c;
                          q.add(new int[]{e[0], c});
                      }
                  }
              }
          }
          return cost[dst] == Integer.MAX_VALUE ? -1 : cost[dst];
      }''', source=S_),
    A('Bellman-Ford, k + 1 rounds', 'Repeat k + 1 times: copy prices, then relax every flight using the OLD prices (so each round adds at most one flight).', 'O(k · E)', 'O(n)', '''
      prices = [∞]; prices[src] = 0
      repeat k + 1 times:
        tmp = copy(prices)
        for (u, v, p) in flights: if prices[u] != ∞ and prices[u] + p < tmp[v]: tmp[v] = prices[u] + p
        prices = tmp
      return prices[dst] or -1''', '''
      public int findCheapestPrice(int n, int[][] flights, int src, int dst, int k) {
          int INF = Integer.MAX_VALUE;
          int[] prices = new int[n];
          Arrays.fill(prices, INF);
          prices[src] = 0;
          for (int round = 0; round <= k; round++) {
              int[] tmp = prices.clone();
              for (int[] f : flights)
                  if (prices[f[0]] != INF && prices[f[0]] + f[2] < tmp[f[1]]) tmp[f[1]] = prices[f[0]] + f[2];
              prices = tmp;
          }
          return prices[dst] == INF ? -1 : prices[dst];
      }''', source=S_, optimal=True),
  ],
  ['Relax from the PREVIOUS round\'s prices (the copy), or one round can chain several flights.', 'k stops = k + 1 flights.'])
T('cheapest-flights-within-k-stops', [('new C().findCheapestPrice(4,new int[][]{{0,1,100},{1,2,100},{2,0,100},{1,3,600},{2,3,200}},0,3,1)', '700'), ('new C().findCheapestPrice(3,new int[][]{{0,1,100},{1,2,100},{0,2,500}},0,2,1)', '200'), ('new C().findCheapestPrice(3,new int[][]{{0,1,100},{1,2,100},{0,2,500}},0,2,0)', '500'), ('new C().findCheapestPrice(3,new int[][]{{0,1,100}},0,2,1)', '-1'), ('new C().findCheapestPrice(5,new int[][]{{0,1,5},{1,2,5},{0,3,2},{3,1,2},{1,4,1},{4,2,1}},0,2,2)', '7')])

pos = {0: ('0', 0, 0), 1: ('1', 2, -1), 2: ('2', 2, 1), 3: ('3', 4, 0)}
fl = [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)]
INF = '∞'; prices = [0, INF, INF, INF]; S = Steps()
S.add('From 0 to 3 with at most k = 1 stop (2 flights). Round i allows i flights.', graph(pos, fl, {0: 'active', 3: 'window'}, notes={i: f'{prices[i]}' for i in range(4)}, directed=True), text('prices', prices))
for rnd in range(2):
    tmp = list(prices); used = {}
    for u, v, p in fl:
        if prices[u] != INF and (tmp[v] == INF or prices[u] + p < tmp[v]): tmp[v] = prices[u] + p; used[(u, v)] = 'active'
    prices = tmp
    S.add(f'Round {rnd + 1}: relax every flight from last round\'s prices.' + (' Route 0→1→3 costs 700 (0→1→2→3 would be 2 stops).' if rnd == 1 else ''), graph(pos, fl, {i: 'done' for i in range(4) if prices[i] != INF}, edge_marks=used, notes={i: f'{prices[i]}' for i in range(4)}, directed=True), text('prices', prices), flights=rnd + 1)
S.add(f'After k + 1 rounds the cheapest price to 3 is {prices[3]}.', graph(pos, fl, {0: 'good', 1: 'good', 3: 'found'}, edge_marks={(0, 1): 'good', (1, 3): 'good'}, notes={i: f'{prices[i]}' for i in range(4)}, directed=True), answer=prices[3])
save('cheapest-flights-within-k-stops', 'n = 4, src = 0, dst = 3, k = 1', S)
