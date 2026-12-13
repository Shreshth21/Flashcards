import heapq
from vlib import Steps, arr, mp, st, lst, chain, text, save

def nodes_view(vals, nxt, ids):
    """vals: id->val, nxt: id->next id."""
    return {i: (vals[i], nxt[i]) for i in ids}

# ---------- Reverse Linked List ----------
vals = [1, 2, 3, 4, 5]
ids = [f'n{i}' for i in range(5)]; val = dict(zip(ids, vals))
nxt = {ids[i]: ids[i + 1] if i + 1 < 5 else None for i in range(5)}
S = Steps(); prev, curr = None, ids[0]
S.add('prev = null, curr = head. Flip one link per step.', lst(nodes_view(val, nxt, ids), pointers={'prev': prev, 'curr': curr}))
while curr:
    ahead = nxt[curr]; nxt[curr] = prev
    S.add(f'Save ahead = {val[ahead] if ahead else "null"}, point {val[curr]}.next back to {val[prev] if prev else "null"}, then move prev and curr forward.', lst(nodes_view(val, nxt, ids), pointers={'prev': curr, 'curr': ahead}, marks={curr: 'active'}))
    prev, curr = curr, ahead
S.add(f'curr is null. prev ({val[prev]}) is the new head: 5 → 4 → 3 → 2 → 1.', lst(nodes_view(val, nxt, ids), pointers={'head': prev}, marks={i: 'good' for i in ids}))
save('reverse-linked-list', 'head = [1,2,3,4,5]', S)

# ---------- Merge Two Sorted Lists ----------
a, b = [1, 2, 4], [1, 3, 4]
S = Steps(); i = j = 0; merged = []
def panels(mi=None, mj=None):
    return (lst(chain(a, 'a'), label='list1', pointers={'l1': f'a{i}' if i < len(a) else None}, marks={f'a{x}': 'done' for x in range(i)} | ({f'a{mi}': 'active'} if mi is not None else {})),
            lst(chain(b, 'b'), label='list2', pointers={'l2': f'b{j}' if j < len(b) else None}, marks={f'b{x}': 'done' for x in range(j)} | ({f'b{mj}': 'active'} if mj is not None else {})),
            lst(chain(merged, 'm') if merged else {'d': ('dummy', None)}, label='merged', pointers={'tail': f'm{len(merged)-1}' if merged else 'd'}))
S.add('A dummy head and a tail pointer. Always attach the smaller front node.', *panels())
while i < len(a) and j < len(b):
    if a[i] <= b[j]:
        merged.append(a[i]); i += 1
        S.add(f'{a[i-1]} ≤ {b[j]}: attach {a[i-1]} from list1.', *panels(mi=i - 1))
    else:
        merged.append(b[j]); j += 1
        S.add(f'{b[j-1]} < {a[i]}: attach {b[j-1]} from list2.', *panels(mj=j - 1))
rest = a[i:] or b[j:]
merged += rest
S.add(f'One list is empty: attach the rest ({rest}) in one step.', *panels())
save('merge-two-sorted-lists', 'list1 = [1,2,4], list2 = [1,3,4]', S)

# ---------- Reorder List ----------
vals = [1, 2, 3, 4, 5]
ids = [f'n{i}' for i in range(5)]; val = dict(zip(ids, vals))
nxt = {ids[i]: ids[i + 1] if i + 1 < 5 else None for i in range(5)}
S = Steps(); slow = fast = ids[0]
S.add('Step 1: find the middle with slow (1 step) and fast (2 steps).', lst(nodes_view(val, nxt, ids), pointers={'slow': slow, 'fast': fast}))
while fast and nxt[fast]:
    slow = nxt[slow]; fast = nxt[nxt[fast]]
    S.add(f'slow → {val[slow]}, fast → {val[fast] if fast else "null"}.', lst(nodes_view(val, nxt, ids), pointers={'slow': slow, 'fast': fast}, marks={slow: 'active'}))
second = nxt[slow]; nxt[slow] = None
S.add(f'Step 2: cut after the middle ({val[slow]}) and reverse the second half.', lst(nodes_view(val, nxt, ids), pointers={'slow': slow}, marks={slow: 'compare'}))
prev, cur = None, second
while cur:
    ahead = nxt[cur]; nxt[cur] = prev
    S.add(f'Reverse: {val[cur]}.next = {val[prev] if prev else "null"}' + (f', then move on to {val[ahead]}.' if ahead else '.'),
          lst(nodes_view(val, nxt, ids), pointers={'prev': cur, 'curr': ahead}, marks={cur: 'active'}))
    prev, cur = cur, ahead
second = prev
order2 = ids[:3] + ['n4', 'n3']
S.add('Second half reversed: 5 → 4. First half: 1 → 2 → 3.', lst(nodes_view(val, nxt, ids), order=order2, pointers={'first': ids[0], 'second': second}, marks={'n4': 'window', 'n3': 'window'}))
first = ids[0]
while second:
    f, s_ = nxt[first], nxt[second]
    nxt[first] = second; nxt[second] = f
    S.add(f'Step 3: weave {val[second]} in after {val[first]}.', lst(nodes_view(val, nxt, ids), order=order2, pointers={'first': f, 'second': s_}, marks={second: 'active'}))
    first, second = f, s_
order = []; c = ids[0]
while c: order.append(c); c = nxt[c]
S.add('Result: 1 → 5 → 2 → 4 → 3.', lst(nodes_view(val, nxt, ids), order=order, marks={i: 'good' for i in ids}))
save('reorder-list', 'head = [1,2,3,4,5]', S)

# ---------- Remove Nth Node From End ----------
vals, n = [1, 2, 3, 4, 5], 2
ids = ['d'] + [f'n{i}' for i in range(5)]
val = {'d': 'dummy', **{f'n{i}': vals[i] for i in range(5)}}
nxt = {ids[i]: ids[i + 1] if i + 1 < len(ids) else None for i in range(len(ids))}
S = Steps(); first = second = 'd'
S.add('Both pointers start at a dummy node before head. First gets a head start of n + 1 steps.', lst(nodes_view(val, nxt, ids), pointers={'first': first, 'second': second}), n=n)
for _ in range(n + 1): first = nxt[first]
S.add(f'first moved {n + 1} steps.', lst(nodes_view(val, nxt, ids), pointers={'first': first, 'second': second}, marks={first: 'active'}), n=n)
while first:
    first = nxt[first]; second = nxt[second]
    S.add('Move both together until first falls off the end.', lst(nodes_view(val, nxt, ids), pointers={'first': first, 'second': second}, marks={second: 'active'}), n=n)
target = nxt[second]
S.add(f'second is just before the target ({val[target]}).', lst(nodes_view(val, nxt, ids), pointers={'second': second}, marks={target: 'bad'}), n=n)
nxt[second] = nxt[target]
keep = [x for x in ids if x != target]
S.add(f'second.next = second.next.next: {val[target]} is skipped. Return dummy.next → [1,2,3,5].', lst({k: (val[k], nxt[k]) for k in keep}, pointers={'second': second}, marks={k: 'good' for k in keep if k != 'd'}), n=n)
save('remove-nth-node-from-end-of-list', 'head = [1,2,3,4,5], n = 2', S)

# ---------- Copy List with Random Pointer (interweave) ----------
vals = [7, 13, 11, 10, 1]; rnd = [None, 0, 4, 2, 0]
ids = [f'n{i}' for i in range(5)]; cids = [f'c{i}' for i in range(5)]
val = {**{ids[i]: vals[i] for i in range(5)}, **{cids[i]: f"{vals[i]}'" for i in range(5)}}
S = Steps()
nxt = {ids[i]: ids[i + 1] if i + 1 < 5 else None for i in range(5)}
rand = lambda i: 'null' if rnd[i] is None else vals[rnd[i]]
def walk(start):
    out = []; c = start
    while c: out.append(c); c = nxt[c]
    return out
def view(start, **kw):
    o = walk(start)
    return lst({k: (val[k], nxt[k]) for k in o}, order=o, **kw)
orig_random = lambda: mp('random', [(vals[i], rand(i)) for i in range(5)])
S.add('Original list. Each node also has a random pointer (table on the right). Three passes, no map.', view('n0'), orig_random())
for i in range(5):
    nxt[cids[i]] = nxt[ids[i]]; nxt[ids[i]] = cids[i]
    S.add(f"Pass 1: new node {vals[i]}' goes right after {vals[i]}: {vals[i]}.next = {vals[i]}', {vals[i]}'.next = {('the old ' + str(vals[i + 1])) if i + 1 < 5 else 'null'}.",
          view('n0', pointers={'itr': ids[i]}, marks={cids[i]: 'active'}), orig_random())
copy_rand = []
for i in range(5):
    if rnd[i] is None:
        cap = f"Pass 2: {vals[i]}.random is null, so {vals[i]}' keeps null."
        copy_rand.append((f"{vals[i]}'", 'null'))
    else:
        r = vals[rnd[i]]
        cap = f"Pass 2: {vals[i]}.random = {r}, so {vals[i]}'.random = {r}.next = {r}' (each copy sits right after its original)."
        copy_rand.append((f"{vals[i]}'", f"{r}'"))
    S.add(cap, view('n0', pointers={'itr': ids[i]}, marks={ids[i]: 'compare', cids[i]: 'active'}),
          mp("copy's random", copy_rand + [(f"{vals[j]}'", '?') for j in range(i + 1, 5)], {f"{vals[i]}'": 'good'}))
for i in range(5):
    nxt[ids[i]] = nxt[cids[i]]
    if nxt[cids[i]] is not None: nxt[cids[i]] = nxt[nxt[cids[i]]]
    last = i == 4
    S.add(f"Pass 3: {vals[i]}.next skips its copy{' (back to ' + str(vals[i + 1]) + ')' if not last else ' (null)'}, and {vals[i]}'.next skips the next original{' (to ' + str(vals[i + 1]) + chr(39) + ')' if not last else ' (null)'}.",
          view('n0', label='original', marks={ids[j]: 'good' for j in range(i + 1)}),
          view('c0', label='copy', marks={**{cids[j]: 'good' for j in range(i)}, cids[i]: 'active'}))
S.add("Two separate lists: the original is back as it was, and res (7') heads a deep copy with the same random pointers.",
      view('n0', label='original'), view('c0', label='copy', marks={c: 'good' for c in cids}), mp("copy's random", copy_rand))
save('copy-list-with-random-pointer', 'head = [[7,null],[13,0],[11,4],[10,2],[1,0]]', S)

# ---------- Add Two Numbers ----------
a, b = [2, 4, 3], [5, 6, 4]
S = Steps(); carry = 0; out = []; i = 0
S.add('Digits are stored ones-first, so add left to right with a carry (342 + 465).', lst(chain(a, 'a'), label='l1'), lst(chain(b, 'b'), label='l2'), carry=0)
while i < len(a) or i < len(b) or carry:
    x = a[i] if i < len(a) else 0; y = b[i] if i < len(b) else 0
    s = x + y + carry; d, c2 = s % 10, s // 10
    out.append(d)
    S.add(f'{x} + {y} + carry {carry} = {s}: write {d}, carry {c2}.', lst(chain(a, 'a'), label='l1', pointers={'l1': f'a{i}' if i < len(a) else None}, marks={f'a{i}': 'active'}), lst(chain(b, 'b'), label='l2', pointers={'l2': f'b{i}' if i < len(b) else None}, marks={f'b{i}': 'active'}), lst(chain(out, 'r'), label='result', marks={f'r{len(out)-1}': 'good'}), carry=c2)
    carry = c2; i += 1
S.add('Both lists and the carry are used up: 342 + 465 = 807, stored as [7,0,8].', lst(chain(out, 'r'), label='result', marks={f'r{k}': 'good' for k in range(len(out))}))
save('add-two-numbers', 'l1 = [2,4,3], l2 = [5,6,4]', S)

# ---------- Linked List Cycle ----------
vals = [3, 2, 0, -4]
ids = [f'n{i}' for i in range(4)]; val = dict(zip(ids, vals))
nxt = {'n0': 'n1', 'n1': 'n2', 'n2': 'n3', 'n3': 'n1'}
S = Steps(); slow = fast = 'n0'
S.add('The tail (-4) points back to 2. slow moves 1 step, fast moves 2.', lst(nodes_view(val, nxt, ids), pointers={'slow': slow, 'fast': fast}))
while True:
    slow = nxt[slow]; fast = nxt[nxt[fast]]
    if slow == fast:
        S.add(f'slow and fast meet at {val[slow]}: there is a cycle.', lst(nodes_view(val, nxt, ids), pointers={'slow': slow, 'fast': fast}, marks={slow: 'found'})); break
    S.add(f'slow → {val[slow]}, fast → {val[fast]}.', lst(nodes_view(val, nxt, ids), pointers={'slow': slow, 'fast': fast}, marks={fast: 'active'}))
save('linked-list-cycle', 'head = [3,2,0,-4], tail → index 1', S)

# ---------- Find the Duplicate Number (Floyd) ----------
nums = [1, 3, 4, 2, 2]
S = Steps()
S.add('Read the array as a linked list: index i points to index nums[i]. Two indices point at the duplicate, so there is a cycle.', arr(nums))
slow = fast = nums[0]
S.add(f'Phase 1: slow = nums[slow], fast = nums[nums[fast]]. Both start at nums[0] = {nums[0]}.', arr(nums, {'slow': slow, 'fast': fast}))
while True:
    slow = nums[slow]; fast = nums[nums[fast]]
    S.add(f'slow → {slow}, fast → {fast}.' + (' They meet inside the cycle.' if slow == fast else ''), arr(nums, {'slow': slow, 'fast': fast}, marks={slow: 'compare'} if slow == fast else None))
    if slow == fast: break
slow = nums[0]
S.add(f'Phase 2: reset slow to nums[0] = {slow}; now move both one step at a time.', arr(nums, {'slow': slow, 'fast': fast}))
while slow != fast:
    slow = nums[slow]; fast = nums[fast]
    S.add(f'slow → {slow}, fast → {fast}.' + (f' They meet at {slow}: the duplicate.' if slow == fast else ''), arr(nums, {'slow': slow, 'fast': fast}, marks={i: 'found' for i, v in enumerate(nums) if v == slow} if slow == fast else None))
save('find-the-duplicate-number', 'nums = [1,3,4,2,2]', S)

# ---------- LRU Cache ----------
cap = 2
S = Steps(); order = []; store = {}  # order: most recent first
def view(m=None):
    ids = ['H'] + [f'k{k}' for k in order] + ['T']
    nodes = {'H': ('head', ids[1])}
    for idx, k in enumerate(order):
        nodes[f'k{k}'] = (f'{k}:{store[k]}', ids[idx + 2])
    nodes['T'] = ('tail', None)
    return lst(nodes, label='most recent → least recent', marks=m or {}), mp('map', [(k, f'node {k}') for k in sorted(store)])
S.add('Map finds a node in O(1); the list keeps usage order. Most recent next to head, LRU next to tail.', *view())
for op in [('put', 1, 1), ('put', 2, 2), ('get', 1), ('put', 3, 3), ('get', 2), ('put', 4, 4), ('get', 1), ('get', 3)]:
    if op[0] == 'put':
        _, k, v = op
        if k in store:
            order.remove(k)
        elif len(store) == cap:
            lru = order.pop(); del store[lru]
            S.add(f'put({k}, {v}): cache full. Evict the least recent key {lru} (next to tail).', *view())
        store[k] = v; order.insert(0, k)
        S.add(f'put({k}, {v}): insert next to head.', *view({f'k{k}': 'active'}))
    else:
        k = op[1]
        if k not in store:
            S.add(f'get({k}): not in the map → -1.', *view())
        else:
            order.remove(k); order.insert(0, k)
            S.add(f'get({k}) = {store[k]}: move it next to head (most recent).', *view({f'k{k}': 'good'}))
save('lru-cache', 'capacity 2: put 1, put 2, get 1, put 3, get 2, put 4, get 1, get 3', S)

# ---------- Merge k Sorted Lists ----------
lists = [[1, 4, 5], [1, 3, 4], [2, 6]]
S = Steps(); pos = [0] * 3; out = []
heap = [(l[0], k) for k, l in enumerate(lists)]; heapq.heapify(heap)
def hv(): return st('min-heap (value from list)', [f'{v} (L{k})' for v, k in sorted(heap)], marks={0: 'active'}, horizontal=True)
S.add('Put each list\'s head in a min-heap. Repeatedly take the smallest and push its successor.', hv(), text('merged', out))
while heap:
    v, k = heapq.heappop(heap); out.append(v); pos[k] += 1
    pushed = ''
    if pos[k] < len(lists[k]):
        heapq.heappush(heap, (lists[k][pos[k]], k)); pushed = f', push {lists[k][pos[k]]} from list {k}'
    S.add(f'Pop {v} (list {k}){pushed}.', hv(), text('merged', out))
save('merge-k-sorted-lists', 'lists = [[1,4,5],[1,3,4],[2,6]]', S)

# ---------- Reverse Nodes in k-Group ----------
vals, k = [1, 2, 3, 4, 5], 2
S = Steps()
cur = list(vals)
S.add('Reverse k = 2 nodes at a time; a final group shorter than k stays as it is.', lst(chain(cur, 'v')))
done = []
for g in range(0, len(vals), k):
    grp = vals[g:g + k]
    if len(grp) < k:
        S.add(f'Only {len(grp)} node left ({grp}), fewer than k: leave it.', lst(chain(done + grp, 'v'), marks={f'v{x}': 'good' for x in range(len(done))} | {f'v{len(done) + x}': 'muted' for x in range(len(grp))}))
        done += grp; break
    S.add(f'Group {grp} has k nodes: reverse it.', lst(chain(done + vals[g:], 'v'), marks={f'v{len(done) + x}': 'active' for x in range(k)} | {f'v{x}': 'good' for x in range(len(done))}))
    done += grp[::-1]
    S.add(f'Now {grp[::-1]}; link the previous group to it and move on.', lst(chain(done + vals[g + k:], 'v'), marks={f'v{x}': 'good' for x in range(len(done))}))
S.add(f'Result: {done}.', lst(chain(done, 'v'), marks={f'v{x}': 'good' for x in range(len(done))}))
save('reverse-nodes-in-k-group', 'head = [1,2,3,4,5], k = 2', S)
