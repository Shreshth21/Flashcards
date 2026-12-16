import copy
from vlib import Steps, arr, mp, st, tree, tree_from_level, grid, text, save

V = lambda N, i: N[i]['val']

# ---------- Invert Binary Tree ----------
N, root = tree_from_level([4, 2, 7, 1, 3, 6, 9])
S = Steps()
S.add('Post-order: invert both subtrees first, then swap them at the node. Leaves come first.', tree(N, root))
done = {}
def inv(i):
    if not i: return
    inv(N[i]['left']); inv(N[i]['right'])
    l, r = N[i]['left'], N[i]['right']
    if not l and not r:
        done[i] = 'good'
        S.add(f'{V(N, i)} is a leaf: both children are null, so it comes back as it is.', tree(N, root, marks={**done, i: 'active'}))
        return
    S.add(f'{V(N, i)}: both subtrees are inverted. Left is {V(N, l)}, right is {V(N, r)}; swap them next.', tree(N, root, marks={**done, i: 'active'}))
    N[i]['left'], N[i]['right'] = r, l
    done[i] = 'good'
    S.add(f'{V(N, i)}: swapped. Left is now {V(N, r)}, right is {V(N, l)}.', tree(N, root, marks={**done, i: 'active'}))
inv(root)
S.add('Back at the root: every node swapped, so the tree is mirrored ([4,7,2,9,6,3,1]).', tree(N, root, marks={k: 'good' for k in N}))
save('invert-binary-tree', 'root = [4,2,7,1,3,6,9]', S)

# ---------- Maximum Depth ----------
N, root = tree_from_level([3, 9, 20, None, None, 15, 7])
S = Steps(); notes = {}
S.add('depth(node) = 1 + max(depth(left), depth(right)); empty = 0. Work bottom-up.', tree(N, root))
def dep(i):
    if not i: return 0
    l = dep(N[i]['left']); r = dep(N[i]['right']); d = 1 + max(l, r); notes[i] = f'd={d}'
    S.add(f'{V(N, i)}: 1 + max({l}, {r}) = {d}.', tree(N, root, marks={i: 'active'}, notes=notes))
    return d
d = dep(root)
S.add(f'Maximum depth = {d}.', tree(N, root, notes=notes, marks={root: 'found'}))
save('maximum-depth-of-binary-tree', 'root = [3,9,20,null,null,15,7]', S)

# ---------- Diameter ----------
N, root = tree_from_level([1, 2, 3, 4, 5])
S = Steps(); notes = {}; best = [0]
S.add('Return each node\'s height; the longest path through a node is left height + right height.', tree(N, root), best=0)
def dfs(i):
    if not i: return 0
    l = dfs(N[i]['left']); r = dfs(N[i]['right'])
    best[0] = max(best[0], l + r); notes[i] = f'h={1 + max(l, r)}'
    S.add(f'{V(N, i)}: left {l} + right {r} = {l + r} edges through it. Best = {best[0]}.', tree(N, root, marks={i: 'active'}, notes=notes), best=best[0])
    return 1 + max(l, r)
dfs(root)
S.add(f'Diameter = {best[0]} (path 4 → 2 → 1 → 3).', tree(N, root, notes=notes, marks={'t3': 'found', 't1': 'found', 't0': 'found', 't2': 'found'}), best=best[0])
save('diameter-of-binary-tree', 'root = [1,2,3,4,5]', S)

# ---------- Balanced Binary Tree ----------
N, root = tree_from_level([1, 2, 2, 3, 3, None, None, 4, 4])
S = Steps(); notes = {}
S.add('Return the height bottom-up, or −1 as soon as a subtree is unbalanced.', tree(N, root))
def bal(i):
    if not i: return 0
    l = bal(N[i]['left'])
    if l == -1: return -1
    r = bal(N[i]['right'])
    if r == -1: return -1
    if abs(l - r) > 1:
        notes[i] = '−1'
        S.add(f'{V(N, i)}: heights {l} and {r} differ by {abs(l - r)} > 1. Unbalanced: return −1 all the way up.', tree(N, root, marks={i: 'bad'}, notes=notes))
        return -1
    notes[i] = f'h={1 + max(l, r)}'
    S.add(f'{V(N, i)}: heights {l} and {r} differ by ≤ 1. Height {1 + max(l, r)}.', tree(N, root, marks={i: 'good'}, notes=notes))
    return 1 + max(l, r)
bal(root)
S.add('Result: false (not height-balanced).', tree(N, root, notes=notes, marks={root: 'bad'}))
save('balanced-binary-tree', 'root = [1,2,2,3,3,null,null,4,4]', S)

# ---------- Same Tree ----------
P_, pr = tree_from_level([1, 2, 3]); Q_, qr = tree_from_level([1, 2, 3])
S = Steps(); mp_ = {}; mq = {}
S.add('Compare node by node: both null → same; one null or different values → not same.', tree(P_, pr, label='p'), tree(Q_, qr, label='q'))
def same(a, b):
    if not a and not b: return True
    if not a or not b or P_[a]['val'] != Q_[b]['val']: return False
    mp_[a] = 'good'; mq[b] = 'good'
    S.add(f'Both nodes are {P_[a]["val"]}: compare their left and right subtrees.', tree(P_, pr, label='p', marks=dict(mp_)), tree(Q_, qr, label='q', marks=dict(mq)))
    return same(P_[a]['left'], Q_[b]['left']) and same(P_[a]['right'], Q_[b]['right'])
same(pr, qr)
S.add('Every pair matched: the trees are the same.', tree(P_, pr, label='p', marks=dict(mp_)), tree(Q_, qr, label='q', marks=dict(mq)))
save('same-tree', 'p = [1,2,3], q = [1,2,3]', S)

# ---------- Subtree of Another Tree ----------
N, root = tree_from_level([3, 4, 5, 1, 2]); Sub, sr = tree_from_level([4, 1, 2])
S = Steps()
def same2(a, b):
    if not a and not b: return True
    if not a or not b or N[a]['val'] != Sub[b]['val']: return False
    return same2(N[a]['left'], Sub[b]['left']) and same2(N[a]['right'], Sub[b]['right'])
S.add('At each node of root, run Same Tree against subRoot.', tree(N, root, label='root'), tree(Sub, sr, label='subRoot'))
def walk(i):
    if not i: return False
    ok = same2(i, sr)
    S.add(f'At {V(N, i)}: ' + ('the subtree here matches subRoot exactly. Return true.' if ok else 'not the same as subRoot. Try its children.'), tree(N, root, label='root', marks={i: 'found' if ok else 'compare'}), tree(Sub, sr, label='subRoot'))
    return ok or walk(N[i]['left']) or walk(N[i]['right'])
walk(root)
save('subtree-of-another-tree', 'root = [3,4,5,1,2], subRoot = [4,1,2]', S)

# ---------- LCA of BST ----------
N, root = tree_from_level([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5])
p, q = 3, 5
S = Steps(); n = root
S.add(f'Walk down from the root: both values smaller → go left, both bigger → go right, otherwise this is the split point. p = {p}, q = {q}.', tree(N, root, marks={k: 'compare' for k in N if N[k]['val'] in (p, q)}))
while True:
    v = N[n]['val']
    if p < v and q < v:
        S.add(f'{p} and {q} are both < {v}: go left.', tree(N, root, marks={n: 'active'})); n = N[n]['left']
    elif p > v and q > v:
        S.add(f'{p} and {q} are both > {v}: go right.', tree(N, root, marks={n: 'active'})); n = N[n]['right']
    else:
        S.add(f'{p} ≤ {v} ≤ {q}: the paths split here. LCA = {v}.', tree(N, root, marks={n: 'found'})); break
save('lowest-common-ancestor-of-a-binary-search-tree', 'root = [6,2,8,0,4,7,9,null,null,3,5], p = 3, q = 5', S)

# ---------- Level Order ----------
N, root = tree_from_level([3, 9, 20, None, None, 15, 7])
S = Steps(); q = [root]; res = []
S.add('Queue from the root. At the start of each level, the queue size is the number of nodes in that level.', tree(N, root), st('queue', [V(N, root)], horizontal=True), text('result', res))
while q:
    level = []; size = len(q)
    for _ in range(size):
        x = q.pop(0); level.append(V(N, x))
        for c in (N[x]['left'], N[x]['right']):
            if c: q.append(c)
    res.append(level)
    S.add(f'Process {size} node(s): {level}. Their children join the queue.', tree(N, root, marks={k: 'good' for k in N if N[k]['val'] in level}), st('queue', [V(N, x) for x in q], horizontal=True), text('result', res))
save('binary-tree-level-order-traversal', 'root = [3,9,20,null,null,15,7]', S)

# ---------- Right Side View ----------
N, root = tree_from_level([1, 2, 3, None, 5, None, 4])
S = Steps(); q = [root]; res = []
S.add('BFS level by level; the last node of each level is the one you see from the right.', tree(N, root), text('view', res))
while q:
    size = len(q); lv = []
    for _ in range(size):
        x = q.pop(0); lv.append(x)
        for c in (N[x]['left'], N[x]['right']):
            if c: q.append(c)
    res.append(V(N, lv[-1]))
    S.add(f'Level {[V(N, x) for x in lv]}: the last one is {V(N, lv[-1])}.', tree(N, root, marks={**{x: 'done' for x in lv}, lv[-1]: 'found'}), text('view', res))
save('binary-tree-right-side-view', 'root = [1,2,3,null,5,null,4]', S)

# ---------- Count Good Nodes ----------
N, root = tree_from_level([3, 1, 4, 3, None, 1, 5])
S = Steps(); marks = {}; notes = {}; cnt = [0]
S.add('Carry the max value on the path from the root. A node is good if its value ≥ that max.', tree(N, root), good=0)
def dfs(i, mx):
    if not i: return
    v = N[i]['val']; good = v >= mx
    if good: cnt[0] += 1
    marks[i] = 'good' if good else 'bad'; notes[i] = f'max {mx}'
    S.add(f'{v} vs path max {mx}: ' + ('good.' if good else 'smaller, not good.'), tree(N, root, marks=dict(marks), notes=dict(notes)), good=cnt[0])
    dfs(N[i]['left'], max(mx, v)); dfs(N[i]['right'], max(mx, v))
dfs(root, N[root]['val'])
S.add(f'{cnt[0]} good nodes.', tree(N, root, marks=dict(marks)), good=cnt[0])
save('count-good-nodes-in-binary-tree', 'root = [3,1,4,3,null,1,5]', S)

# ---------- Validate BST ----------
N, root = tree_from_level([5, 1, 4, None, None, 3, 6])
S = Steps(); marks = {}; notes = {}
fmt = lambda x: '-∞' if x == float('-inf') else '∞' if x == float('inf') else x
S.add('Each node must sit strictly inside (low, high) inherited from its ancestors.', tree(N, root))
def valid(i, lo, hi):
    if not i: return True
    v = N[i]['val']; ok = lo < v < hi
    marks[i] = 'good' if ok else 'bad'; notes[i] = f'({fmt(lo)},{fmt(hi)})'
    S.add(f'{v} must be in ({fmt(lo)}, {fmt(hi)}): ' + ('ok.' if ok else 'it is not. Invalid BST.'), tree(N, root, marks=dict(marks), notes=dict(notes)))
    return ok and valid(N[i]['left'], lo, v) and valid(N[i]['right'], v, hi)
valid(root, float('-inf'), float('inf'))
save('validate-binary-search-tree', 'root = [5,1,4,null,null,3,6]', S)

# ---------- Kth Smallest in BST ----------
N, root = tree_from_level([5, 3, 6, 2, 4, None, None, 1]); k = 3
S = Steps(); stack = []; cur = root; cnt = 0; visited = {}
S.add('In-order traversal visits a BST in sorted order. Stop at the k-th visit.', tree(N, root), st('stack', []), k=k)
while True:
    while cur:
        stack.append(cur); cur = N[cur]['left']
    S.add('Go left as far as possible, pushing nodes.', tree(N, root, marks={**visited, **{x: 'compare' for x in stack}}), st('stack', [V(N, x) for x in stack]), k=k, count=cnt)
    cur = stack.pop(); cnt += 1; visited[cur] = 'done'
    if cnt == k:
        S.add(f'Pop {V(N, cur)}: visit #{cnt} = k. Answer {V(N, cur)}.', tree(N, root, marks={**visited, cur: 'found'}), st('stack', [V(N, x) for x in stack]), k=k, count=cnt); break
    S.add(f'Pop {V(N, cur)}: visit #{cnt}. Move to its right child.', tree(N, root, marks={**visited, cur: 'active'}), st('stack', [V(N, x) for x in stack]), k=k, count=cnt)
    cur = N[cur]['right']
save('kth-smallest-element-in-a-bst', 'root = [5,3,6,2,4,null,null,1], k = 3', S, approach='Iterative in-order, stop early')

# Same tree, recursive: count starts at k and counts down, shared by every call.
S = Steps(); calls = []; visited = {}; cnt = k; res = -1
def view(**marks):
    return (tree(N, root, marks={**{x: 'compare' for x in calls}, **visited, **marks}), st('call stack', [V(N, x) for x in calls]))
S.add('In-order: left, node, right. A BST comes out in sorted order, so start count at k and count down.', *view(), count=cnt, res=res)
def dfs(i):
    global cnt, res
    if not i or cnt <= 0: return
    v = V(N, i); calls.append(i)
    if N[i]['left']: S.add(f'At {v}: go left first.', *view(**{i: 'active'}), count=cnt, res=res)
    dfs(N[i]['left'])
    cnt -= 1
    if cnt == 0:
        res = N[i]['val']; visited[i] = 'found'
        S.add(f'Count {v}: count is 0, so res = {v}.' + (f' Its right child {V(N, N[i]["right"])} is skipped.' if N[i]['right'] else ''), *view(), count=cnt, res=res)
    else:
        visited[i] = 'done'
        S.add(f'Count {v}: count is {cnt}' + (', not 0 yet.' if cnt > 0 else ', below 0, so res stays.' + (f' Its right child {V(N, N[i]["right"])} is skipped.' if N[i]['right'] else '')), *view(**{i: 'active'}), count=cnt, res=res)
    dfs(N[i]['right']); calls.pop()
dfs(root)
S.add(f'Done without visiting the rest. Return res = {res}.', *view(), count=cnt, res=res)
save('kth-smallest-element-in-a-bst', 'root = [5,3,6,2,4,null,null,1], k = 3', S, approach='Recursive in-order with a counter')

# ---------- Construct from Preorder + Inorder ----------
pre, ino = [3, 9, 20, 15, 7], [9, 3, 15, 20, 7]
S = Steps(); pos = {v: i for i, v in enumerate(ino)}; built = {}; p = [0]
def view(lo=None, hi=None, m=None):
    rootid = 'v3' if 'v3' in built else None
    return (arr(pre, {'next': p[0]} if p[0] < len(pre) else None, label='preorder', marks={i: 'done' for i in range(p[0])}),
            arr(ino, rng=(lo, hi) if lo is not None and lo <= hi else None, label='inorder', marks={m: 'active'} if m is not None else None),
            tree(built, rootid) if built else text('tree', 'empty'))
S.add('The next root is preorder[preIndex]; its position in inorder splits left and right subtrees.', *view())
def build(lo, hi, parent=None, side=None):
    if lo > hi: return None
    v = pre[p[0]]; p[0] += 1; m = pos[v]; nid = f'v{v}'
    built[nid] = {'val': v, 'left': None, 'right': None}
    if parent: built[parent][side] = nid
    S.add(f'Root {v}; inorder index {m}. Left subtree = inorder[{lo}..{m-1}], right = inorder[{m+1}..{hi}].', *view(lo, hi, m))
    build(lo, m - 1, nid, 'left'); build(m + 1, hi, nid, 'right')
    return nid
build(0, len(ino) - 1)
S.add('All preorder values used: tree rebuilt.', tree(built, 'v3', marks={k: 'good' for k in built}))
save('construct-binary-tree-from-preorder-and-inorder-traversal', 'preorder = [3,9,20,15,7], inorder = [9,3,15,20,7]', S)

# ---------- Binary Tree Max Path Sum ----------
N, root = tree_from_level([-10, 9, 20, None, None, 15, 7])
S = Steps(); notes = {}; best = [float('-inf')]
S.add('gain(node) = best downward path from it (negative branches dropped). The best path bending at a node = val + left gain + right gain.', tree(N, root))
def gain(i):
    if not i: return 0
    l = max(0, gain(N[i]['left'])); r = max(0, gain(N[i]['right'])); v = N[i]['val']
    best[0] = max(best[0], v + l + r); g = v + max(l, r); notes[i] = f'gain {g}'
    S.add(f'{v}: path through it = {v} + {l} + {r} = {v + l + r}. Best = {best[0]}. Pass up gain {g}.', tree(N, root, marks={i: 'active'}, notes=dict(notes)), best=best[0])
    return g
gain(root)
S.add(f'Maximum path sum = {best[0]} (15 → 20 → 7).', tree(N, root, notes=notes, marks={'t2': 'found', 't5': 'found', 't6': 'found'}), best=best[0])
save('binary-tree-maximum-path-sum', 'root = [-10,9,20,null,null,15,7]', S)

# ---------- Serialize / Deserialize ----------
N, root = tree_from_level([1, 2, 3, None, None, 4, 5])
S = Steps(); out = []; seen = {}
S.add('Serialize in pre-order: value, then left, then right; write N for every null.', tree(N, root), arr([], label='tokens'))
def ser(i):
    if not i:
        out.append('N')
        S.add('null → write N.', tree(N, root, marks=dict(seen)), arr(out, label='tokens', marks={len(out) - 1: 'muted'}, indices=False)); return
    out.append(N[i]['val']); seen[i] = 'done'
    S.add(f'Write {N[i]["val"]}, then its left and right.', tree(N, root, marks={**seen, i: 'active'}), arr(out, label='tokens', marks={len(out) - 1: 'active'}, indices=False))
    ser(N[i]['left']); ser(N[i]['right'])
ser(root)
S.add(f'String: "{",".join(map(str, out))}". Deserialize reads the tokens in the same order: a number makes a node and recurses left then right; N returns null.', tree(N, root, marks={k: 'good' for k in N}), arr(out, label='tokens', indices=False))
save('serialize-and-deserialize-binary-tree', 'root = [1,2,3,null,null,4,5]', S)

# ---------- Tries ----------
def trie_view(T, marks=None, label=None):
    nodes = {}
    for nid, (ch, kids, end) in T.items():
        nodes[nid] = {'val': ('•' if nid == 'r' else ch) + ('*' if end else ''), 'children': list(kids.values())}
    return tree(nodes, 'r', marks=marks, label=label)

# Implement Trie
T = {'r': ('', {}, False)}; cnt = [0]
def ins(w):
    n = 'r'; path = []
    for c in w:
        kids = T[n][1]
        if c not in kids:
            cnt[0] += 1; nid = f'x{cnt[0]}'; T[nid] = (c, {}, False); kids[c] = nid
        n = kids[c]; path.append(n)
    ch, kids, _ = T[n]; T[n] = (ch, kids, True)
    return path
def find(s):
    n = 'r'; path = []
    for c in s:
        if c not in T[n][1]: return None, path
        n = T[n][1][c]; path.append(n)
    return n, path
S = Steps()
S.add('Each node is a letter; * marks the end of a stored word.', trie_view(T))
p = ins('apple'); S.add('insert("apple"): create a node per letter, mark the last one.', trie_view(T, {x: 'active' for x in p}))
n, p = find('app'); S.add('search("app"): the path exists, but the last p has no end mark → false.', trie_view(T, {**{x: 'compare' for x in p}, p[-1]: 'bad'}))
S.add('startsWith("app"): the path exists → true.', trie_view(T, {x: 'good' for x in p}))
p = ins('app'); S.add('insert("app"): the nodes already exist; just mark the second p as an end.', trie_view(T, {x: 'active' for x in p}))
n, p = find('app'); S.add('search("app"): path exists and ends on a marked node → true.', trie_view(T, {**{x: 'compare' for x in p}, p[-1]: 'found'}))
save('implement-trie-prefix-tree', 'insert apple, search app, startsWith app, insert app, search app', S)

# Add and Search Words
T = {'r': ('', {}, False)}; cnt = [0]
S = Steps()
for w in ['bad', 'dad', 'mad']:
    p = ins(w)
S.add('addWord("bad"), ("dad"), ("mad"): a normal trie.', trie_view(T))
def dfs(i, n, word, tried):
    if i == len(word): return T[n][2]
    c = word[i]
    if c == '.':
        for ch, kid in T[n][1].items():
            tried.append(kid)
            S.add(f'"{word}": "." at position {i} tries every child; trying "{ch}".', trie_view(T, {x: 'compare' for x in tried}))
            if dfs(i + 1, kid, word, tried): return True
        return False
    kid = T[n][1].get(c)
    if not kid: return False
    tried.append(kid)
    return dfs(i + 1, kid, word, tried)
tried = []; ok = dfs(0, 'r', '.ad', tried)
S.add('".ad" matched "bad" (the first branch worked) → true.', trie_view(T, {x: 'good' for x in tried[:1]} | {x: 'found' for x in tried[-2:]}))
tried = []; ok2 = dfs(0, 'r', 'b..', tried)
S.add('"b.." → follow b, then any letter twice → "bad" → true.', trie_view(T, {x: 'found' for x in tried}))
save('design-add-and-search-words-data-structure', 'addWord bad, dad, mad; search ".ad", "b.."', S)

# Word Search II
board = [list('oaan'), list('etae'), list('ihkr'), list('iflv')]
words = ['oath', 'pea', 'eat', 'rain']
T = {'r': ('', {}, False)}; cnt = [0]; word_at = {}
for w in words:
    p = ins(w); word_at[p[-1]] = w
S = Steps(); found = []
S.add('Put all words in a trie, then DFS the board from every cell, walking the trie alongside. Paths that leave the trie stop at once.', grid(board), text('found', found))
R, C = 4, 4
def dfs(r, c, n, path):
    if r < 0 or c < 0 or r >= R or c >= C or (r, c) in path: return
    ch = board[r][c]; kid = T[n][1].get(ch)
    if not kid: return
    path = path + [(r, c)]
    if kid in word_at:
        found.append(word_at.pop(kid))
        S.add(f'Path spells "{found[-1]}": a word ends here. Add it (and clear it so it is not added twice).', grid(board, {pp: 'found' for pp in path}), text('found', found))
    elif len(path) >= 2:
        S.add(f'"{"".join(board[a][b] for a, b in path)}" is a prefix in the trie: keep going.', grid(board, {**{pp: 'window' for pp in path[:-1]}, path[-1]: 'active'}), text('found', found))
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        dfs(r + dr, c + dc, kid, path)
for r in range(R):
    for c in range(C):
        dfs(r, c, 'r', [])
S.add(f'Done: {", ".join(found)}. "pea" and "rain" have no path on the board.', grid(board), text('found', found))
save('word-search-ii', 'board 4×4, words = ["oath","pea","eat","rain"]', S)
