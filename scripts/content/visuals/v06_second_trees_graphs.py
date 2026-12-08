"""Second walkthroughs: Trees, Heap, Backtracking, Graphs, Advanced Graphs."""
import heapq
from collections import deque, Counter
from vlib import Steps, arr, mp, st, text, grid, graph, tree, tree_from_level, heap_tree, save

V = lambda N, i: N[i]['val']

# ---------------------------------------------------------------- Max Depth: BFS level count
N, root = tree_from_level([3, 9, 20, None, None, 15, 7]); S = Steps(); q = [root]; depth = 0; seen = []
S.add('BFS one level at a time. Each full level processed adds 1 to the depth.', tree(N, root, marks={root: 'active'}), st('queue', [V(N, root)], horizontal=True), depth=0)
while q:
    depth += 1; level = q; q = []
    for i in level:
        for c in (N[i]['left'], N[i]['right']):
            if c: q.append(c)
    seen += level
    S.add(f'Level {depth}: {", ".join(str(V(N, i)) for i in level)}. Queue their children.', tree(N, root, marks={**{i: 'done' for i in seen}, **{i: 'active' for i in level}}), st('queue', [V(N, i) for i in q], horizontal=True), depth=depth)
S.add(f'Queue empty: depth = {depth}. Uses O(width) memory instead of recursion.', tree(N, root, marks={i: 'found' for i in N}), depth=depth)
save('maximum-depth-of-binary-tree', 'root = [3,9,20,null,null,15,7]', S, approach='BFS level count')

# ---------------------------------------------------------------- Level Order: DFS with depth
N, root = tree_from_level([3, 9, 20, None, None, 15, 7]); S = Steps(); levels = []
S.add('Pre-order DFS, carrying the depth. A node at depth d appends to levels[d] (creating it the first time).', tree(N, root), text('levels', levels))
def dfs(i, d):
    if not i: return
    if d == len(levels): levels.append([])
    levels[d].append(V(N, i))
    S.add(f'Visit {V(N, i)} at depth {d}: levels[{d}] = {levels[d]}.', tree(N, root, marks={i: 'active'}, notes={i: f'd={d}'}), text('levels', levels))
    dfs(N[i]['left'], d + 1); dfs(N[i]['right'], d + 1)
dfs(root, 0)
S.add('DFS visits left before right, so each level is filled left to right: same result as BFS.', tree(N, root, marks={i: 'found' for i in N}), text('levels', levels))
save('binary-tree-level-order-traversal', 'root = [3,9,20,null,null,15,7]', S, approach='DFS with depth')

# ---------------------------------------------------------------- Validate BST: in-order traversal
N, root = tree_from_level([5, 1, 4, None, None, 3, 6]); S = Steps(); out = []; done = [False]
S.add('In-order (left, node, right) visits a valid BST in strictly increasing order. Check each value against the previous one.', tree(N, root), text('in-order so far', out))
def ino(i):
    if not i or done[0]: return
    ino(N[i]['left'])
    if done[0]: return
    v = V(N, i)
    if out and v <= out[-1]:
        S.add(f'Visit {v}: not bigger than the previous {out[-1]}. Not a BST → false.', tree(N, root, marks={i: 'bad'}), text('in-order so far', out + [v])); done[0] = True; return
    out.append(v)
    S.add(f'Visit {v}: bigger than the previous value. OK.', tree(N, root, marks={i: 'good'}), text('in-order so far', out))
    ino(N[i]['right'])
ino(root)
save('validate-binary-search-tree', 'root = [5,1,4,null,null,3,6]', S, approach='In-order traversal')

# ---------------------------------------------------------------- Right Side View: DFS right-first
N, root = tree_from_level([1, 2, 3, None, 5, None, 4]); S = Steps(); res = []
S.add('DFS that visits the right child first. The first node reached at each new depth is the one visible from the right.', tree(N, root), text('view', res))
def rdfs(i, d):
    if not i: return
    if d == len(res):
        res.append(V(N, i))
        S.add(f'{V(N, i)} is the first node seen at depth {d}: add it.', tree(N, root, marks={i: 'good'}, notes={i: f'd={d}'}), text('view', res))
    else:
        S.add(f'{V(N, i)} at depth {d}: that depth already has a node further right. Skip.', tree(N, root, marks={i: 'muted'}, notes={i: f'd={d}'}), text('view', res))
    rdfs(N[i]['right'], d + 1); rdfs(N[i]['left'], d + 1)
rdfs(root, 0)
S.add(f'Right side view: {res}.', tree(N, root, marks={i: 'found' for i in N if V(N, i) in res}), text('view', res))
save('binary-tree-right-side-view', 'root = [1,2,3,null,5,null,4]', S, approach='DFS right-first')

# ---------------------------------------------------------------- Serialize: BFS level order
N, root = tree_from_level([1, 2, 3, None, None, 4, 5]); S = Steps(); q = deque([root]); out = []; seen = []
S.add('Serialize with BFS: write each node\'s value, or N for a missing child, in level order.', tree(N, root), text('output', '""'))
while q:
    i = q.popleft()
    if i is None:
        out.append('N'); continue
    out.append(str(V(N, i))); seen.append(i)
    q.append(N[i]['left']); q.append(N[i]['right'])
    S.add(f'Take {V(N, i)}; queue its two child slots (N for empty).', tree(N, root, marks={**{j: 'done' for j in seen}, i: 'active'}), text('output', '"' + ','.join(out) + '"'))
S.add('Deserialize reads the same order back: each node takes the next two tokens as its children.', tree(N, root, marks={j: 'found' for j in N}), text('output', '"' + ','.join(out) + '"'))
save('serialize-and-deserialize-binary-tree', 'root = [1,2,3,null,null,4,5]', S, approach='BFS level order')

# ---------------------------------------------------------------- Kth Largest in Array: min-heap of size k
nums, k = [3, 2, 1, 5, 6, 4], 2; h = []; S = Steps()
S.add('Keep only the k = 2 largest values in a min-heap. Its top is the smallest of them: the k-th largest.', arr(nums), heap_tree(h, label='min-heap'))
for i, x in enumerate(nums):
    heapq.heappush(h, x)
    if len(h) > k:
        out = heapq.heappop(h)
        S.add(f'Push {x}; size {k + 1} > k, so pop the smallest ({out}).', arr(nums, {'i': i}, marks={i: 'active'}), heap_tree(list(h), label='min-heap'))
    else:
        S.add(f'Push {x}.', arr(nums, {'i': i}, marks={i: 'active'}), heap_tree(list(h), label='min-heap'))
S.add(f'Top = {h[0]}: the 2nd largest. O(n log k), always.', heap_tree(list(h), marks={0: 'found'}, label='min-heap'), answer=h[0])
save('kth-largest-element-in-an-array', 'nums = [3,2,1,5,6,4], k = 2', S, approach='Min-heap of size k')

# ---------------------------------------------------------------- K Closest: quickselect
pts = [[3, 3], [5, -1], [-2, 4], [1, 1]]; k = 2; S = Steps()
d = lambda p: p[0] ** 2 + p[1] ** 2
lab = lambda: [f'({p[0]},{p[1]}) d={d(p)}' for p in pts]
S.add('Partition by squared distance (last point is the pivot). Smaller distances go left. Stop when the pivot lands at index k.', arr(lab()))
lo, hi = 0, len(pts) - 1
while lo < hi:
    pivot = d(pts[hi]); store = lo
    for i in range(lo, hi):
        if d(pts[i]) < pivot:
            pts[i], pts[store] = pts[store], pts[i]; store += 1
    pts[hi], pts[store] = pts[store], pts[hi]
    S.add(f'Partition [{lo}, {hi}] around d = {pivot}: it lands at index {store}.', arr(lab(), {'p': store}, rng=(lo, hi), marks={store: 'active'}))
    if store == k: break
    if store < k: lo = store + 1
    else:
        S.add(f'{store} > k = {k}: the answer is further left. hi = {store - 1}.', arr(lab(), rng=(lo, store - 1))); hi = store - 1
S.add(f'Everything before index {k} is closer than everything after: answer = first {k}. Average O(n).', arr(lab(), rng=(0, k - 1), marks={0: 'found', 1: 'found'}))
save('k-closest-points-to-origin', 'points = [[3,3],[5,-1],[-2,4],[1,1]], k = 2', S, approach='Quickselect')

# ---------------------------------------------------------------- Task Scheduler: max-heap simulation
tasks, n = ['A', 'A', 'A', 'B', 'B', 'B'], 2
cnt = Counter(tasks); h = [(-c, t) for t, c in cnt.items()]; heapq.heapify(h); q = deque(); time = 0; done = []; S = Steps()
S.add('Max-heap of remaining counts. A task that just ran waits in a queue until it may run again (n = 2 later).', heap_tree([f'{t}×{-c}' for c, t in h], label='heap'), st('cooling', [], horizontal=True), text('schedule', ''))
while h or q:
    time += 1
    if h:
        c, t = heapq.heappop(h); c += 1; done.append(t)
        if c: q.append((c, t, time + n))
        msg = f'Time {time}: run {t}.' + (f' {t} cools until time {time + n}.' if c else ' No more of it.')
    else:
        done.append('idle'); msg = f'Time {time}: everything is cooling: idle.'
    if q and q[0][2] == time:
        c, t, _ = q.popleft(); heapq.heappush(h, (c, t)); msg += f' {t} is ready again.'
    S.add(msg, heap_tree([f'{t}×{-c}' for c, t in h], label='heap'), st('cooling', [f'{t}×{-c} @{r}' for c, t, r in q], horizontal=True), text('schedule', ' '.join(done)), time=time)
S.add(f'Finished at time {time}. The formula gets this without simulating.', text('schedule', ' '.join(done)), time=time)
save('task-scheduler', 'tasks = ["A","A","A","B","B","B"], n = 2', S, approach='Max-heap simulation')

# ---------------------------------------------------------------- Subsets: cascading
nums = [1, 2, 3]; res = [[]]; S = Steps()
S.add('Start with just the empty subset.', arr(nums), text('subsets', res))
for i, x in enumerate(nums):
    new = [s + [x] for s in res]; res += new
    S.add(f'Add {x} to a copy of every subset so far: {new}. Total {len(res)}.', arr(nums, {'x': i}, marks={i: 'active'}), text('subsets', res))
S.add('Each number doubles the list: 2³ = 8 subsets, no recursion.', arr(nums), text('subsets', res))
save('subsets', 'nums = [1,2,3]', S, approach='Cascading')

# ---------------------------------------------------------------- Combination Sum: decision tree
c = [2, 3, 6, 7]; target = 7; S = Steps(); cur = []; res = []
S.add('At each step: take candidate i again (stay on i), or move on to i + 1 for good.', arr(c), text('current', cur), text('results', res), total=0)
def f(i, tot):
    if tot == target:
        res.append(list(cur)); S.add(f'Total hits 7: record {cur}.', arr(c), text('current', cur), text('results', res), total=tot); return
    if i >= len(c) or tot > target:
        return
    if tot + c[i] > target:   # candidates are sorted, so every later one overshoots too
        over = c[i:]
        S.add(f'From {cur or "[]"} (total {tot}), taking any of {over} goes past 7: each is a dead end.', arr(c, marks={j: 'bad' for j in range(i, len(c))}), text('current', cur), text('results', res), total=tot)
        return
    cur.append(c[i])
    S.add(f'Take {c[i]} (stay on it): {cur}, total {tot + c[i]}.', arr(c, {'i': i}, marks={i: 'active'}), text('current', cur), text('results', res), total=tot + c[i])
    f(i, tot + c[i]); cur.pop()
    f(i + 1, tot)
f(0, 0)
S.add('Both combinations found. Without sorting, this tree must try every overshooting branch one by one; the sorted loop stops at the first.', arr(c), text('results', res))
save('combination-sum', 'candidates = [2,3,6,7], target = 7', S, approach='Decision tree: take again or move on')

# ---------------------------------------------------------------- Number of Islands: BFS
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
g = [list(r) for r in ['11000', '11000', '00100', '00011']]; seen = set(); count = 0; S = Steps()
S.add('Scan the grid. New land starts an island; a queue spreads to its neighbours level by level.', grid(g))
for r in range(4):
    for c0 in range(5):
        if g[r][c0] == '1' and (r, c0) not in seen:
            count += 1; q = deque([(r, c0)]); seen.add((r, c0)); wave = 0
            S.add(f'Land at ({r},{c0}): island #{count}. Queue it.', grid(g, {**{p: 'done' for p in seen}, (r, c0): 'active'}), islands=count)
            while q:
                nxt = []
                for _ in range(len(q)):
                    a, b = q.popleft()
                    for dr, dc in D4:
                        x, y = a + dr, b + dc
                        if 0 <= x < 4 and 0 <= y < 5 and g[x][y] == '1' and (x, y) not in seen:
                            seen.add((x, y)); q.append((x, y)); nxt.append((x, y))
                if nxt:
                    wave += 1
                    S.add(f'Wave {wave}: queue {len(nxt)} neighbouring land cell(s), marking them when queued.', grid(g, {**{p: 'done' for p in seen}, **{p: 'active' for p in nxt}}), islands=count)
S.add(f'{count} islands. Same O(m·n) as DFS, with a queue instead of recursion.', grid(g, {p: 'found' for p in seen}), islands=count)
save('number-of-islands', 'grid 4×5, three islands', S, approach='BFS flood fill')

# ---------------------------------------------------------------- Clone Graph: BFS
pos = {1: ('1', 0, 0), 2: ('2', 2, 0), 3: ('3', 2, 2), 4: ('4', 0, 2)}
E = [(1, 2), (2, 3), (3, 4), (4, 1)]; adj = {1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3]}
S = Steps(); copies = [1]; q = deque([1]); wired = []
S.add('Copy node 1 and queue it. The map old → copy doubles as the visited set.', graph(pos, E, {1: 'active'}), mp('map old → copy', [('1', "1′")]), st('queue', ['1'], horizontal=True))
while q:
    u = q.popleft(); new = []
    for v in adj[u]:
        if v not in copies: copies.append(v); q.append(v); new.append(v)
        wired.append((u, v))
    S.add(f'Pop {u}. ' + (f'Copy {", ".join(map(str, new))} and queue them. ' if new else '') + f"Add {', '.join(f'{v}′' for v in adj[u])} to {u}′'s neighbours.", graph(pos, E, {**{x: 'done' for x in copies}, u: 'active'}, edge_marks={(u, v): 'active' for v in adj[u]}), mp('map old → copy', [(str(x), f'{x}′') for x in copies]), st('queue', [str(x) for x in q], horizontal=True))
S.add('Queue empty: every copy exists and every neighbour list is wired. Return 1′.', graph(pos, E, {x: 'found' for x in copies}), mp('map old → copy', [(str(x), f'{x}′') for x in copies]))
save('clone-graph', 'adjList = [[2,4],[1,3],[2,4],[1,3]]', S, approach='BFS with a map')

# ---------------------------------------------------------------- Course Schedule: DFS three states (with a cycle)
pos = {0: ('0', 0, 1), 1: ('1', 1.5, 0), 2: ('2', 1.5, 2), 3: ('3', 3, 1)}
E = [(0, 1), (1, 3), (3, 2), (2, 1)]; adj = {0: [1], 1: [3], 2: [1], 3: [2]}
state = {u: 0 for u in pos}; S = Steps()
name = {0: 'unvisited', 1: 'on path', 2: 'done'}; mk = {0: None, 1: 'active', 2: 'done'}
view = lambda hl=None, em=None: graph(pos, E, {u: (mk[s] if hl != u else 'bad') for u, s in state.items() if mk[s] or hl == u}, edge_marks=em, notes={u: name[s] for u, s in state.items()}, directed=True)
S.add('Prereqs [[1,0],[3,1],[2,3],[1,2]]: 1 → 3 → 2 → 1 is a loop. DFS marks nodes "on path" while exploring them.', view())
found = [False]
def dfs(u, frm=None):
    if found[0]: return
    if state[u] == 1:
        found[0] = True
        S.add(f'Edge {frm} → {u} reaches {u}, which is still on the current path: a cycle. Return false.', view(u, {(frm, u): 'bad'})); return
    if state[u] == 2: return
    state[u] = 1
    S.add(f'Enter {u}: mark it on the path.', view(None, {(frm, u): 'active'} if frm is not None else None))
    for v in adj[u]:
        dfs(v, u)
        if found[0]: return
    state[u] = 2
for u in pos:
    if not found[0] and state[u] == 0: dfs(u)
save('course-schedule', 'numCourses = 4, prerequisites = [[1,0],[3,1],[2,3],[1,2]]', S, approach='DFS with three states')

# ---------------------------------------------------------------- Course Schedule II: DFS post-order
pos = {0: ('0', 0, 1), 1: ('1', 1.5, 0), 2: ('2', 1.5, 2), 3: ('3', 3, 1)}
E = [(0, 1), (0, 2), (1, 3), (2, 3)]; adj = {0: [1, 2], 1: [3], 2: [3], 3: []}
state = {u: 0 for u in pos}; order = []; S = Steps()
S.add('DFS each course. A course finishes after every course that depends on it; reversing the finish order gives a valid schedule.', graph(pos, E, directed=True), text('finish order', order))
def post(u):
    state[u] = 1
    S.add(f'Enter {u}.', graph(pos, E, {**{x: 'done' for x in order}, u: 'active'}, directed=True), text('finish order', order))
    for v in adj[u]:
        if state[v] == 0: post(v)
    state[u] = 2; order.append(u)
    S.add(f'All of {u}\'s dependants are finished: {u} finishes.', graph(pos, E, {**{x: 'done' for x in order}, u: 'good'}, directed=True), text('finish order', order))
for u in pos:
    if state[u] == 0: post(u)
S.add(f'Reverse the finish order: {order[::-1]}.', graph(pos, E, {x: 'found' for x in order}, directed=True), text('schedule', order[::-1]))
save('course-schedule-ii', 'numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]', S, approach='DFS post-order')

# ---------------------------------------------------------------- Word Ladder: one-directional BFS trying letters
words = {'hot', 'dot', 'dog', 'lot', 'log', 'cog'}
pos = {'hit': ('hit', 0, 1), 'hot': ('hot', 1.5, 1), 'dot': ('dot', 3, 0), 'lot': ('lot', 3, 2), 'dog': ('dog', 4.5, 0), 'log': ('log', 4.5, 2), 'cog': ('cog', 6, 1)}
E = [('hit', 'hot'), ('hot', 'dot'), ('hot', 'lot'), ('dot', 'lot'), ('dot', 'dog'), ('lot', 'log'), ('dog', 'log'), ('dog', 'cog'), ('log', 'cog')]
S = Steps(); q = deque(['hit']); steps = 1; seen = ['hit']; dct = set(words)
S.add('From each word, try all 26 letters in every position; keep the results that are in the dictionary (and remove them).', graph(pos, E, {'hit': 'active'}), st('queue', ['hit'], horizontal=True), words=1)
done = False
while q and not done:
    nxt = []
    for _ in range(len(q)):
        w = q.popleft()
        for i in range(3):
            for ch in 'abcdefghijklmnopqrstuvwxyz':
                x = w[:i] + ch + w[i + 1:]
                if x in dct: dct.discard(x); nxt.append(x); q.append(x)
    steps += 1; seen += nxt
    done = 'cog' in nxt
    S.add(f'Level {steps}: {", ".join(nxt)} found by changing one letter ({len(nxt)} × 3 × 26 tries behind them).' + (' "cog" reached.' if done else ''), graph(pos, E, {**{x: 'done' for x in seen}, **{x: ('found' if x == 'cog' else 'active') for x in nxt}}), st('queue', list(q), horizontal=True), words=steps)
S.add(f'Answer {steps}. Bidirectional BFS meets in the middle and expands far fewer words on big dictionaries.', graph(pos, E, {x: 'found' for x in ['hit', 'hot', 'dot', 'dog', 'cog']}), words=steps)
save('word-ladder', 'hit → cog', S, approach='BFS trying every letter')

# ---------------------------------------------------------------- Network Delay: Bellman-Ford
pos = {1: ('1', 0, 0), 2: ('2', 2, -1), 3: ('3', 2, 1), 4: ('4', 4, 0)}
E = [(1, 2, 1), (1, 3, 4), (2, 3, 2), (2, 4, 6), (3, 4, 1)]
INF = float('inf'); dist = {1: 0, 2: INF, 3: INF, 4: INF}; S = Steps()
times = [(3, 4, 1), (2, 4, 6), (2, 3, 2), (1, 3, 4), (1, 2, 1)]   # input order matters for how fast it settles
fmt = lambda: {u: ('∞' if dist[u] == INF else dist[u]) for u in pos}
S.add('Bellman-Ford: relax every edge in input order, n − 1 = 3 times. After round r, every best path using up to r edges is known.', graph(pos, E, {1: 'active'}, notes=fmt(), directed=True), text('edge order', ', '.join(f'{u}→{v}' for u, v, _ in times)))
for rnd in range(1, 4):
    changed = {}; msgs = []
    for u, v, w in times:
        if dist[u] != INF and dist[u] + w < dist[v]:
            msgs.append(f"{v}: {'∞' if dist[v] == INF else dist[v]} → {dist[u] + w} via {u}")
            dist[v] = dist[u] + w; changed[(u, v)] = 'active'
    S.add(f'Round {rnd}: ' + ('; '.join(msgs) if msgs else 'nothing improves') + '.', graph(pos, E, {u: 'done' for u in pos if dist[u] != INF}, edge_marks=changed, notes=fmt(), directed=True))
S.add(f'Last node hears it at time {max(dist.values())}. O(V·E): slower than Dijkstra, but it also works with negative weights.', graph(pos, E, {u: 'found' for u in pos}, notes=fmt(), directed=True), answer=max(dist.values()))
save('network-delay-time', '4 nodes, start k = 1', S, approach='Bellman-Ford')

# ---------------------------------------------------------------- Cheapest Flights: BFS by number of flights
pos = {0: ('0', 0, 0), 1: ('1', 2, -1), 2: ('2', 2, 1), 3: ('3', 4, 0)}
fl = [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)]; adj = {u: [(v, p) for a, v, p in fl if a == u] for u in pos}
INF = float('inf'); cost = {0: 0, 1: INF, 2: INF, 3: INF}; q = deque([(0, 0)]); S = Steps()
fmt = lambda: {u: ('∞' if cost[u] == INF else cost[u]) for u in pos}
S.add('BFS where level L = routes using L flights. Stop after k + 1 = 2 levels. Queue a city only when a route to it got cheaper.', graph(pos, fl, {0: 'active'}, notes=fmt(), directed=True), st('queue (city, cost)', ['(0,0)'], horizontal=True))
for level in range(2):
    used = {}
    for _ in range(len(q)):
        u, c0 = q.popleft()
        for v, p in adj[u]:
            if c0 + p < cost[v]:
                cost[v] = c0 + p; q.append((v, c0 + p)); used[(u, v)] = 'active'
    S.add(f'Flights {level + 1}: ' + ', '.join(f'{v} for {cost[v]}' for (_, v) in used) + '.', graph(pos, fl, {u: 'done' for u in pos if cost[u] != INF}, edge_marks=used, notes=fmt(), directed=True), st('queue (city, cost)', [f'({a},{b})' for a, b in q], horizontal=True))
S.add(f'Cheapest to 3 within 1 stop: {cost[3]}.', graph(pos, fl, {0: 'good', 1: 'good', 3: 'found'}, edge_marks={(0, 1): 'good', (1, 3): 'good'}, notes=fmt(), directed=True), answer=cost[3])
save('cheapest-flights-within-k-stops', 'n = 4, src = 0, dst = 3, k = 1', S, approach='BFS by number of flights')

# ---------------------------------------------------------------- Min Cost to Connect Points: Kruskal
pts = [(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]
pos = {i: (f'{i}', p[0] / 1.6, -p[1] / 2.2) for i, p in enumerate(pts)}
edges = sorted((abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1]), i, j) for i in range(5) for j in range(i + 1, 5))
par = list(range(5))
def find(x):
    while par[x] != x: x = par[x]
    return x
S = Steps(); tree_e = []; total = 0
S.add(f'Kruskal: sort all {len(edges)} edges by cost, then take each one that joins two different components.', graph(pos, [], notes={i: f'({p[0]},{p[1]})' for i, p in enumerate(pts)}), text('cheapest edges', [f'{i}-{j}:{w}' for w, i, j in edges[:6]]))
for w, i, j in edges:
    if len(tree_e) == 4: break
    a, b = find(i), find(j)
    if a == b:
        S.add(f'Edge {i}–{j} (cost {w}): both already connected. Skip.', graph(pos, tree_e + [(i, j, w)], {i: 'muted', j: 'muted'}, edge_marks={(i, j): 'bad'}), total=total); continue
    par[a] = b; tree_e.append((i, j, w)); total += w
    S.add(f'Edge {i}–{j} (cost {w}) joins two components. Take it. Total {total}.', graph(pos, tree_e, {i: 'active', j: 'active'}, edge_marks={(i, j): 'active'}), total=total)
S.add(f'n − 1 = 4 edges taken: minimum cost {total}. O(n² log n) for the sort.', graph(pos, tree_e, {i: 'found' for i in range(5)}), total=total)
save('min-cost-to-connect-all-points', 'points = [[0,0],[2,2],[3,10],[5,2],[7,0]]', S, approach="Kruskal's algorithm")

# ---------------------------------------------------------------- Swim in Rising Water: binary search + BFS
G = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]; n = 5
def reach(t):
    if G[0][0] > t: return set(), False
    seen = {(0, 0)}; q = deque([(0, 0)])
    while q:
        r, c = q.popleft()
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            a, b = r + dr, c + dc
            if 0 <= a < n and 0 <= b < n and (a, b) not in seen and G[a][b] <= t: seen.add((a, b)); q.append((a, b))
    return seen, (n - 1, n - 1) in seen
lo, hi = max(G[0][0], G[-1][-1]), n * n - 1; S = Steps()
S.add(f'Guess a time t and BFS through cells ≤ t. Binary-search the smallest t that reaches the corner: t in [{lo}, {hi}].', grid(G), lo=lo, hi=hi)
while lo < hi:
    mid = (lo + hi) // 2; seen, ok = reach(mid)
    S.add(f't = {mid}: ' + ('the corner is reachable. Try smaller: hi = mid.' if ok else f'stuck after {len(seen)} cells. Need more: lo = mid + 1.'), grid(G, {**{p: 'window' for p in seen}, **({(n - 1, n - 1): 'found'} if ok else {})}), lo=lo, hi=hi, t=mid)
    if ok: hi = mid
    else: lo = mid + 1
S.add(f'Smallest working time: {lo}. O(n² log n²).', grid(G, {p: 'window' for p in reach(lo)[0]}), answer=lo)
save('swim-in-rising-water', '5×5 spiral grid', S, approach='Binary search on time + BFS')

# ---------------------------------------------------------------- Alien Dictionary: DFS post-order
pos = {'w': ('w', 0, 0), 'e': ('e', 1.5, 0), 'r': ('r', 3, 0), 't': ('t', 4.5, 0), 'f': ('f', 6, 0)}
E = [('t', 'f'), ('w', 'e'), ('r', 't'), ('e', 'r')]; adj = {c: [b for a, b in E if a == c] for c in pos}
state = {}; out = []; S = Steps()
S.add('Edges from neighbouring words: t<f, w<e, r<t, e<r. DFS each letter; a letter finishes after everything that must come after it.', graph(pos, E, directed=True), text('finish order', ''))
def dfs(c):
    state[c] = 1
    S.add(f'Enter "{c}".', graph(pos, E, {**{x: 'done' for x in out}, c: 'active'}, directed=True), text('finish order', ''.join(out)))
    for nb in adj[c]:
        if nb not in state: dfs(nb)
    state[c] = 2; out.append(c)
for c in ['t', 'w', 'r', 'e', 'f']:
    if c not in state: dfs(c)
S.add(f'Finish order "{"".join(out)}"; reversed it is the alphabet "{"".join(out[::-1])}". A node still "on path" when revisited would mean a contradiction → "".', graph(pos, E, {x: 'found' for x in out}, directed=True), text('alphabet', ''.join(out[::-1])))
save('alien-dictionary', 'words = ["wrt","wrf","er","ett","rftt"]', S, approach='DFS post-order')
