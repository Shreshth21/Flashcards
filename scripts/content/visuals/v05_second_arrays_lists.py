"""Second walkthroughs: Arrays & Hashing, Two Pointers, Sliding Window, Stack, Binary Search, Linked List.
Each runs the named (non-optimal) approach on a small example."""
import heapq
from collections import Counter
from vlib import Steps, arr, mp, st, lst, chain, text, grid, heap_tree, save

# ---------------------------------------------------------------- Top K Frequent: min-heap of size k
nums, k = [1, 1, 1, 2, 2, 3], 2
cnt = Counter(nums); S = Steps(); h = []
show = lambda: heap_tree([f'{n}×{f}' for f, n in h], label='min-heap by count')
S.add('Count each number. Then keep a min-heap of at most k = 2 entries, ordered by count.', arr(nums), mp('count', cnt.items()), show())
for n, f in cnt.items():
    heapq.heappush(h, (f, n))
    if len(h) > k:
        out = heapq.heappop(h)
        S.add(f'Push {n} (count {f}). The heap now holds 3 > k entries, so pop the smallest count: {out[1]}×{out[0]}.', mp('count', cnt.items(), marks={str(n): 'active'}), show())
    else:
        S.add(f'Push {n} (count {f}). Heap size {len(h)} ≤ k.', mp('count', cnt.items(), marks={str(n): 'active'}), show())
S.add(f'The heap keeps the k most frequent: {sorted(n for _, n in h)}. O(n log k).', show(), text('answer', sorted(n for _, n in h)))
save('top-k-frequent-elements', 'nums = [1,1,1,2,2,3], k = 2', S, approach='Min-heap of size k')

# ---------------------------------------------------------------- Product Except Self: prefix and suffix arrays
nums = [1, 2, 3, 4]; n = 4
pre = [1] * n; suf = [1] * n; S = Steps()
S.add('prefix[i] = product of everything left of i; suffix[i] = product of everything right of i. Answer = prefix × suffix.', arr(nums, label='nums'))
for i in range(1, n):
    pre[i] = pre[i - 1] * nums[i - 1]
S.add(f'Left to right: prefix[i] = prefix[i−1] × nums[i−1] → {pre}.', arr(nums, label='nums'), arr(pre, label='prefix'))
for i in range(n - 2, -1, -1):
    suf[i] = suf[i + 1] * nums[i + 1]
S.add(f'Right to left: suffix[i] = suffix[i+1] × nums[i+1] → {suf}.', arr(nums, label='nums'), arr(pre, label='prefix'), arr(suf, label='suffix'))
res = [pre[i] * suf[i] for i in range(n)]
for i in range(n):
    S.add(f'res[{i}] = {pre[i]} × {suf[i]} = {res[i]}.', arr(nums, {'i': i}, marks={i: 'muted'}, label='nums'), arr(pre, marks={i: 'active'}, label='prefix'), arr(suf, marks={i: 'active'}, label='suffix'), arr(res[:i + 1] + ['·'] * (n - i - 1), marks={i: 'good'}, label='res'))
S.add('Same answer as the optimal version, which saves memory by folding the suffix product into a single variable.', arr(res, marks={i: 'found' for i in range(n)}, label='res'))
save('product-of-array-except-self', 'nums = [1,2,3,4]', S, approach='Prefix and suffix arrays')

# ---------------------------------------------------------------- Trapping Rain Water: prefix/suffix max arrays
h = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]; n = len(h)
lm = [0] * n; rm = [0] * n
lm[0] = h[0]
for i in range(1, n): lm[i] = max(lm[i - 1], h[i])
rm[-1] = h[-1]
for i in range(n - 2, -1, -1): rm[i] = max(rm[i + 1], h[i])
S = Steps()
S.add('Water above bar i = min(tallest bar on its left, tallest on its right) − height. Precompute both sides.', arr(h, bars=True, label='height'))
S.add(f'Left to right: leftMax[i] = max(leftMax[i−1], height[i]).', arr(h, bars=True, label='height'), arr(lm, label='leftMax'))
S.add(f'Right to left: rightMax[i] = max(rightMax[i+1], height[i]).', arr(h, bars=True, label='height'), arr(lm, label='leftMax'), arr(rm, label='rightMax'))
water = [0] * n; total = 0
for i in range(n):
    water[i] = min(lm[i], rm[i]) - h[i]; total += water[i]
    if water[i]:
        S.add(f'i = {i}: min({lm[i]}, {rm[i]}) − {h[i]} = {water[i]}. Total {total}.', arr(h, {'i': i}, bars=True, fill=water, marks={i: 'active'}, label='height'), arr(lm, marks={i: 'window'}, label='leftMax'), arr(rm, marks={i: 'window'}, label='rightMax'), total=total)
S.add(f'Total water: {total}. O(n) time but O(n) extra space; two pointers removes the arrays.', arr(h, bars=True, fill=water, label='height'), total=total)
save('trapping-rain-water', 'height = [0,1,0,2,1,0,1,3,2,1,2,1]', S, approach='Prefix and suffix max arrays')

# ---------------------------------------------------------------- Longest Substring: sliding window with a set
s = 'abcabcbb'; S = Steps(); seen = set(); l = 0; best = 0
S.add('Grow the window to the right. If the new char is already in the window, shrink from the left one char at a time until it is gone.', arr(list(s)), text('window set', '{}'), best=0)
for r, c in enumerate(s):
    removed = []
    while c in seen:
        seen.discard(s[l]); removed.append(s[l]); l += 1
    seen.add(c); best = max(best, r - l + 1)
    msg = f'Add "{c}".' if not removed else f'"{c}" is already in the window: drop {", ".join(chr(34) + x + chr(34) for x in removed)} from the left, then add it.'
    S.add(msg + f' Window "{s[l:r + 1]}", length {r - l + 1}.', arr(list(s), {'l': l, 'r': r}, rng=(l, r), marks={r: 'active'}), text('window set', '{' + ','.join(sorted(seen)) + '}'), best=best)
S.add(f'Longest = {best}. Each char enters and leaves the set once: O(n), but the left edge creeps one step at a time.', arr(list(s)), best=best)
save('longest-substring-without-repeating-characters', 's = "abcabcbb"', S, approach='Sliding window with a set')

# ---------------------------------------------------------------- Permutation in String: two count arrays + matches
s1, s2 = 'ab', 'eidbaooo'; m = len(s1)
c1 = [0] * 26; c2 = [0] * 26
for ch in s1: c1[ord(ch) - 97] += 1
for ch in s2[:m]: c2[ord(ch) - 97] += 1
matches = sum(1 for i in range(26) if c1[i] == c2[i])
def nz(c): return [(chr(97 + i), c[i]) for i in range(26) if c[i]]
S = Steps()
S.add(f'Counts for s1 and for the first window "{s2[:m]}". matches = letters (of 26) whose counts agree = {matches}.', arr(list(s2), rng=(0, m - 1)), mp('s1 counts', nz(c1)), mp('window counts', nz(c2)), matches=matches)
found = matches == 26
for hi in range(m, len(s2)):
    if found: break
    lo = hi - m
    for idx, d in ((ord(s2[hi]) - 97, 1), (ord(s2[lo]) - 97, -1)):
        if c1[idx] == c2[idx]: matches -= 1
        c2[idx] += d
        if c1[idx] == c2[idx]: matches += 1
    found = matches == 26
    S.add(f'Slide: add "{s2[hi]}", remove "{s2[lo]}". Each change updates matches only for that letter → {matches}.' + (' All 26 agree: found!' if found else ''), arr(list(s2), rng=(lo + 1, hi), marks={hi: 'active', lo: 'muted'}), mp('s1 counts', nz(c1)), mp('window counts', nz(c2)), matches=matches)
S.add('Window "ba" is a permutation of "ab": true.', arr(list(s2), rng=(3, 4), marks={3: 'found', 4: 'found'}), matches=26)
save('permutation-in-string', 's1 = "ab", s2 = "eidbaooo"', S, approach='Two count arrays + matches')

# ---------------------------------------------------------------- Sliding Window Maximum: max-heap with lazy removal
nums, k = [1, 3, -1, -3, 5, 3, 6, 7], 3; h = []; out = []; S = Steps()
hv = lambda: heap_tree([f'{-v}@{i}' for v, i in h], label='max-heap (value@index)')
S.add('Push every (value, index) into a max-heap. The top is the max, but it may have slid out of the window: pop those lazily.', arr(nums), hv())
for i, x in enumerate(nums):
    heapq.heappush(h, (-x, i))
    if i < k - 1:
        S.add(f'Push {x}@{i}.', arr(nums, {'i': i}, rng=(0, i), marks={i: 'active'}), hv()); continue
    stale = []
    while h[0][1] <= i - k: stale.append(heapq.heappop(h))
    out.append(-h[0][0])
    S.add(f'Push {x}@{i}.' + (f' Top {", ".join(f"{-v}@{j}" for v, j in stale)} is outside the window: pop.' if stale else '') + f' Max of [{i - k + 1}, {i}] = {out[-1]}.', arr(nums, {'i': i}, rng=(i - k + 1, i), marks={i: 'active'}), hv(), text('output', out))
S.add(f'Output {out}. O(n log n): the heap can hold stale entries, unlike the deque.', arr(nums), text('output', out))
save('sliding-window-maximum', 'nums = [1,3,-1,-3,5,3,6,7], k = 3', S, approach='Max-heap')

# ---------------------------------------------------------------- Daily Temperatures: right to left with jumps
t = [73, 74, 75, 71, 69, 72, 76, 73]; n = len(t); res = [0] * n; S = Steps()
S.add('Fill answers from the right. To find a warmer day for i, hop through answers already known: j → j + res[j].', arr(t, label='temps'), arr(res, label='res'))
for i in range(n - 2, -1, -1):
    j = i + 1; path = [j]
    while j < n and t[j] <= t[i]:
        if res[j] == 0: j = n; break
        j += res[j]; path.append(j)
    if j < n: res[i] = j - i
    hops = ' → '.join(str(p) for p in path if p < n)
    S.add(f'i = {i} ({t[i]}): check {hops}. ' + (f'Day {j} ({t[j]}) is warmer: res = {res[i]}.' if j < n else 'Nothing warmer: res = 0.'), arr(t, {'i': i}, marks={**{p: 'window' for p in path if p < n}, i: 'active', **({j: 'good'} if j < n else {})}, label='temps'), arr(res, marks={i: 'active'}, label='res'))
S.add(f'res = {res}. The jumps skip days that cannot be the answer, so it stays O(n) with O(1) extra space.', arr(res, marks={i: 'found' for i in range(n)}, label='res'))
save('daily-temperatures', 'temperatures = [73,74,75,71,69,72,76,73]', S, approach='Right to left with jumps')

# ---------------------------------------------------------------- Largest Rectangle: previous / next smaller arrays
hs = [2, 1, 5, 6, 2, 3]; n = len(hs); S = Steps()
left = [-1] * n; right = [n] * n; stack = []
for i in range(n):
    while stack and hs[stack[-1]] >= hs[i]: stack.pop()
    left[i] = stack[-1] if stack else -1; stack.append(i)
stack = []
for i in range(n - 1, -1, -1):
    while stack and hs[stack[-1]] >= hs[i]: stack.pop()
    right[i] = stack[-1] if stack else n; stack.append(i)
S.add('The biggest rectangle using bar i as its height stretches until a shorter bar on each side.', arr(hs, bars=True, label='heights'))
S.add('left[i] = index of the previous shorter bar (−1 if none), found with an increasing stack.', arr(hs, bars=True, label='heights'), arr(left, label='left'))
S.add(f'right[i] = index of the next shorter bar ({n} if none), same stack from the right.', arr(hs, bars=True, label='heights'), arr(left, label='left'), arr(right, label='right'))
best = 0
for i in range(n):
    w = right[i] - left[i] - 1; area = hs[i] * w; best = max(best, area)
    S.add(f'Bar {i} (height {hs[i]}): width = {right[i]} − ({left[i]}) − 1 = {w}, area {area}. Best {best}.', arr(hs, {'i': i}, bars=True, rng=(left[i] + 1, right[i] - 1), marks={i: 'active'}, label='heights'), arr(left, marks={i: 'window'}, label='left'), arr(right, marks={i: 'window'}, label='right'), best=best)
S.add(f'Largest rectangle: {best} (bars 5 and 6, width 2).', arr(hs, bars=True, rng=(2, 3), marks={2: 'found', 3: 'found'}, label='heights'), best=best)
save('largest-rectangle-in-histogram', 'heights = [2,1,5,6,2,3]', S, approach='Previous/next smaller arrays')

# ---------------------------------------------------------------- Car Fleet: sort + monotonic stack
target = 12; pos = [10, 8, 0, 5, 3]; spd = [2, 4, 1, 1, 3]
cars = sorted(zip(pos, spd), reverse=True); S = Steps(); stack = []
times = [(target - p) / s for p, s in cars]
fmt = lambda x: str(int(x)) if x == int(x) else f'{x:.2f}'
S.add('Sort cars by position, closest to the target first. Time to arrive = (target − position) / speed.', arr([f'{p}' for p, _ in cars], label='position (sorted)'), arr([fmt(x) for x in times], label='hours to arrive'))
for i, ((p, s), tm) in enumerate(zip(cars, times)):
    stack.append(tm)
    if len(stack) >= 2 and stack[-1] <= stack[-2]:
        stack.pop()
        S.add(f'Car at {p} would arrive in {fmt(tm)} h, no later than the fleet ahead ({fmt(stack[-1])} h): it catches up and merges. Pop it.', arr([f'{q}' for q, _ in cars], {'car': i}, marks={i: 'muted'}, label='position (sorted)'), st('fleet times', [fmt(x) for x in stack]))
    else:
        S.add(f'Car at {p} arrives in {fmt(tm)} h, later than anything ahead: a new fleet. Push.', arr([f'{q}' for q, _ in cars], {'car': i}, marks={i: 'active'}, label='position (sorted)'), st('fleet times', [fmt(x) for x in stack]))
S.add(f'{len(stack)} fleets reach the target.', st('fleet times', [fmt(x) for x in stack]), fleets=len(stack))
save('car-fleet', 'target = 12, position = [10,8,0,5,3], speed = [2,4,1,1,3]', S, approach='Sort + monotonic stack')

# ---------------------------------------------------------------- Min Stack: two stacks
S = Steps(); vals = []; mins = []; outs = []
def ms(m=None): return [st('vals', vals), st('mins', mins, marks=m)]
S.add('Two stacks side by side: vals, and mins[i] = the minimum of vals[0..i].', *ms())
for op, v in [('push', -2), ('push', 0), ('push', -3), ('getMin', None), ('pop', None), ('top', None), ('getMin', None)]:
    if op == 'push':
        vals.append(v); mins.append(min(v, mins[-1]) if mins else v)
        S.add(f'push({v}): vals gets {v}; mins gets min({v}, previous min) = {mins[-1]}.', *ms())
    elif op == 'pop':
        a = vals.pop(); b = mins.pop()
        S.add(f'pop(): remove {a} from vals and {b} from mins together. The old minimum comes back by itself.', *ms())
    elif op == 'top':
        outs.append(vals[-1]); S.add(f'top() = {vals[-1]}.', *ms(), text('returned', outs))
    else:
        outs.append(mins[-1]); S.add(f'getMin() = top of mins = {mins[-1]}.', *ms({str(len(mins) - 1): 'active'}), text('returned', outs))
save('min-stack', 'push(-2), push(0), push(-3), getMin, pop, top, getMin', S, approach='Two stacks')

# ---------------------------------------------------------------- Search a 2D Matrix: staircase
M = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]; target = 13; r, c = 0, 3; S = Steps(); path = []
S.add('Start at the top-right. Everything left of it is smaller, everything below it is bigger.', grid(M, {(0, 3): 'active'}), target=target)
while r < 3 and c >= 0:
    path.append((r, c)); v = M[r][c]
    if v == target:
        S.add(f'{v} == {target}: found.', grid(M, {**{p: 'muted' for p in path}, (r, c): 'found'})); break
    if v > target:
        S.add(f'{v} > {target}: the whole column below is bigger too. Move left.', grid(M, {**{p: 'muted' for p in path}, (r, c): 'bad'}), target=target); c -= 1
    else:
        S.add(f'{v} < {target}: the whole row to the left is smaller too. Move down.', grid(M, {**{p: 'muted' for p in path}, (r, c): 'compare'}), target=target); r += 1
else:
    S.add(f'Walked off the grid: {target} is not there. At most m + n steps.', grid(M, {p: 'muted' for p in path}), answer='false')
save('search-a-2d-matrix', 'matrix 3×4, target = 13', S, approach='Staircase from the top-right')

# ---------------------------------------------------------------- Search in Rotated: find pivot, then binary search
nums = [4, 5, 6, 7, 0, 1, 2]; target = 0; lo, hi = 0, 6; S = Steps()
S.add('Phase 1: binary-search the index of the minimum (where the rotation happened).', arr(nums, {'lo': lo, 'hi': hi}))
while lo < hi:
    mid = (lo + hi) // 2
    if nums[mid] > nums[hi]:
        S.add(f'nums[mid] = {nums[mid]} > nums[hi] = {nums[hi]}: the drop is to the right of mid. lo = mid + 1.', arr(nums, {'lo': lo, 'mid': mid, 'hi': hi}, rng=(lo, hi), marks={mid: 'compare'}))
        lo = mid + 1
    else:
        S.add(f'nums[mid] = {nums[mid]} ≤ nums[hi] = {nums[hi]}: the minimum is at mid or to its left. hi = mid.', arr(nums, {'lo': lo, 'mid': mid, 'hi': hi}, rng=(lo, hi), marks={mid: 'compare'}))
        hi = mid
pv = lo
lo, hi = (pv, 6) if nums[pv] <= target <= nums[6] else (0, pv - 1)
S.add(f'Pivot = {pv}. Both [0, {pv - 1}] and [{pv}, 6] are sorted; {target} fits in [{lo}, {hi}].', arr(nums, {'pivot': pv}, rng=(lo, hi), marks={pv: 'good'}))
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] == target:
        S.add(f'Phase 2: plain binary search. nums[{mid}] = {target}: found.', arr(nums, {'mid': mid}, marks={mid: 'found'})); break
    if nums[mid] < target: lo = mid + 1
    else:
        S.add(f'Phase 2: nums[{mid}] = {nums[mid]} > {target}: hi = mid − 1.', arr(nums, {'lo': lo, 'mid': mid, 'hi': hi}, rng=(lo, hi), marks={mid: 'compare'})); hi = mid - 1
save('search-in-rotated-sorted-array', 'nums = [4,5,6,7,0,1,2], target = 0', S, approach='Find the pivot, then binary search')

# ---------------------------------------------------------------- Find the Duplicate: binary search on values
nums = [1, 3, 4, 2, 2]; lo, hi = 1, 4; S = Steps()
S.add('Values are 1..4 but there are 5 numbers. Binary-search the VALUE: if more than mid numbers are ≤ mid, the duplicate is ≤ mid.', arr(nums), lo=lo, hi=hi)
while lo < hi:
    mid = (lo + hi) // 2; cnt = sum(1 for x in nums if x <= mid)
    if cnt > mid:
        S.add(f'mid = {mid}: {cnt} numbers are ≤ {mid}, more than {mid}. Duplicate is in [{lo}, {mid}].', arr(nums, marks={i: ('active' if x <= mid else 'muted') for i, x in enumerate(nums)}), lo=lo, hi=mid, mid=mid, count=cnt); hi = mid
    else:
        S.add(f'mid = {mid}: {cnt} number(s) ≤ {mid}, not more than {mid}. Duplicate is in [{mid + 1}, {hi}].', arr(nums, marks={i: ('active' if x <= mid else 'muted') for i, x in enumerate(nums)}), lo=mid + 1, hi=hi, mid=mid, count=cnt); lo = mid + 1
S.add(f'lo = hi = {lo}: the duplicate is {lo}. O(n log n), array untouched.', arr(nums, marks={i: 'found' for i, x in enumerate(nums) if x == lo}), answer=lo)
save('find-the-duplicate-number', 'nums = [1,3,4,2,2]', S, approach='Binary search on the value range')

# ---------------------------------------------------------------- Merge k Sorted Lists: divide and conquer
lists = [[1, 4, 5], [1, 3, 4], [2, 6]]; S = Steps()
def panels(ls, marks=()):
    return [arr(l, marks={j: 'active' for j in range(len(l))} if i in marks else None, label=f'list {i}') for i, l in enumerate(ls) if l]
S.add('Merge lists in pairs, like merge sort: each round halves the number of lists.', *panels(lists))
step = 1; rnd = 1
while step < len(lists):
    merged_pairs = []
    for i in range(0, len(lists) - step, step * 2):
        a, b = lists[i], lists[i + step]
        lists[i] = sorted(a + b); lists[i + step] = []
        merged_pairs.append((i, i + step))
    S.add(f'Round {rnd}: merge ' + ', '.join(f'list {a} with list {b}' for a, b in merged_pairs) + '.', *panels(lists, marks=[a for a, _ in merged_pairs]))
    step *= 2; rnd += 1
S.add(f'One list left: {lists[0]}. log k rounds, each touching all N nodes: O(N log k).', arr(lists[0], marks={j: 'found' for j in range(len(lists[0]))}, label='result'))
save('merge-k-sorted-lists', 'lists = [[1,4,5],[1,3,4],[2,6]]', S, approach='Divide and conquer')

# ---------------------------------------------------------------- Reverse Linked List: recursion
vals = [1, 2, 3, 4, 5]; ids = [f'n{i}' for i in range(5)]; val = dict(zip(ids, vals))
nxt = {ids[i]: ids[i + 1] if i < 4 else None for i in range(5)}; S = Steps()
view = lambda ptr, m=None: lst({i: (val[i], nxt[i]) for i in ids}, order=ids, pointers=ptr, marks=m)
S.add('reverse(head) first reverses everything after head, then hooks head on at the end.', view({'head': 'n0'}))
for d in range(4):
    S.add(f'reverse({vals[d]}) calls reverse({vals[d + 1]}) on the rest.', view({'head': ids[d + 1]}, {ids[j]: 'muted' for j in range(d + 1)}), text('call stack', [f'reverse({vals[j]})' for j in range(d + 2)]))
S.add('reverse(5): last node, return it. It becomes newHead.', view({'newHead': 'n4'}, {'n4': 'found'}), text('call stack', [f'reverse({v})' for v in vals]))
for d in range(3, -1, -1):
    a, b = ids[d], ids[d + 1]
    nxt[b] = a; nxt[a] = None
    S.add(f'Back in reverse({vals[d]}): head.next.next = head makes {vals[d + 1]} → {vals[d]}; head.next = null.', view({'newHead': 'n4', 'head': a}, {a: 'active', b: 'window'}), text('call stack', [f'reverse({vals[j]})' for j in range(d + 1)]))
S.add('Every call returned newHead (5): 5 → 4 → 3 → 2 → 1. O(n) time, O(n) stack.', view({'newHead': 'n4'}, {i: 'found' for i in ids}))
save('reverse-linked-list', 'head = [1,2,3,4,5]', S, approach='Recursion')

# ---------------------------------------------------------------- Copy List with Random: hashmap
data = [(7, None), (13, 0), (11, 4), (10, 2), (1, 0)]
oids = [f'o{i}' for i in range(5)]; cids = [f'c{i}' for i in range(5)]
orig = lst({oids[i]: (data[i][0], oids[i + 1] if i < 4 else None) for i in range(5)}, order=oids, label='original')
rtext = text('random', ', '.join(f'{data[i][0]}→{"null" if data[i][1] is None else data[data[i][1]][0]}' for i in range(5)))
S = Steps(); made = []
S.add('Pass 1: create a copy of every node and remember original → copy in a map.', orig, rtext)
for i in range(5):
    made.append(i)
    S.add(f'Copy {data[i][0]}.', lst({oids[j]: (data[j][0], oids[j + 1] if j < 4 else None) for j in range(5)}, order=oids, marks={oids[i]: 'active'}, label='original'), mp('original → copy', [(data[j][0], f"{data[j][0]}′") for j in made], marks={str(data[i][0]): 'active'}))
copies = {cids[i]: (f"{data[i][0]}′", None) for i in range(5)}
S.add('Pass 2: copy.next = map[orig.next], copy.random = map[orig.random].', lst(copies, order=cids, label='copies'), rtext)
for i in range(5):
    copies[cids[i]] = (f"{data[i][0]}′", cids[i + 1] if i < 4 else None)
    rr = 'null' if data[i][1] is None else f"{data[data[i][1]][0]}′"
    S.add(f"{data[i][0]}′.next = {f'{data[i + 1][0]}′' if i < 4 else 'null'}, {data[i][0]}′.random = {rr}.", lst(copies, order=cids, marks={cids[i]: 'active'}, label='copies'))
S.add('A full deep copy. O(n) time, O(n) for the map; interweaving avoids the map.', lst(copies, order=cids, marks={c: 'found' for c in cids}, label='copies'), text('random (copies)', ', '.join(f"{data[i][0]}′→{'null' if data[i][1] is None else str(data[data[i][1]][0]) + '′'}" for i in range(5))))
save('copy-list-with-random-pointer', 'head = [[7,null],[13,0],[11,4],[10,2],[1,0]]', S, approach='HashMap original → copy')
