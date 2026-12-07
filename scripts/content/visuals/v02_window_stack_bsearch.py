import math
from vlib import Steps, arr, mp, st, grid, text, save

# ---------- Best Time to Buy and Sell Stock ----------
p = [7, 1, 5, 3, 6, 4]
S = Steps(); mn, best, mi = p[0], 0, 0
S.add('Track the cheapest price so far; selling today earns price − cheapest.', arr(p, {'i': 0}, marks={0: 'compare'}), min=mn, best=best)
for i in range(1, len(p)):
    profit = p[i] - mn
    nb = max(best, profit)
    cap = f'Sell at {p[i]}: profit {p[i]} − {mn} = {profit}' + (f', new best {nb}.' if nb > best else '.')
    best = nb
    if p[i] < mn:
        mn, mi = p[i], i
        cap += f' {p[i]} is the new cheapest price.'
    S.add(cap, arr(p, {'i': i}, marks={mi: 'compare', i: 'active'} if mi != i else {i: 'compare'}), min=mn, best=best)
S.add(f'Max profit = {best}.', arr(p, marks={1: 'good', 4: 'good'}), text('answer', best))
save('best-time-to-buy-and-sell-stock', 'prices = [7,1,5,3,6,4]', S)

# ---------- Longest Substring Without Repeating ----------
s = 'abcabcbb'
S = Steps(); last = {}; left = 0; best = 0
S.add('Grow the window to the right; remember the last index of each char.', arr(list(s)), mp('last index', []), best=0)
for r, c in enumerate(s):
    jump = c in last and last[c] >= left
    if jump:
        old = left; left = last[c] + 1
    last[c] = r
    best = max(best, r - left + 1)
    cap = (f'"{c}" was seen at {last_prev} inside the window: jump left from {old} to {left}. ' if False else '')
    if jump:
        cap = f'"{c}" repeats inside the window, so left jumps past its last position to {left}. '
    else:
        cap = f'"{c}" is new in the window. '
    cap += f'Window "{s[left:r+1]}", length {r - left + 1}.'
    S.add(cap, arr(list(s), {'left': left, 'right': r}, rng=(left, r), marks={r: 'active'}), mp('last index', sorted(last.items()), {c: 'active'}), best=best)
S.add(f'Longest = {best}.', arr(list(s)), text('answer', best))
save('longest-substring-without-repeating-characters', 's = "abcabcbb"', S)

# ---------- Longest Repeating Character Replacement ----------
s, k = 'AABABBA', 1
S = Steps(); count = {}; l = 0; maxf = 0; res = 0
S.add('Valid window: size − (count of its most frequent letter) ≤ k.', arr(list(s)), mp('count', []), k=k)
for r, c in enumerate(s):
    count[c] = count.get(c, 0) + 1
    maxf = max(maxf, count[c])
    size = r - l + 1
    if size - maxf > k:
        S.add(f'Add "{c}": size {size} − maxFreq {maxf} = {size - maxf} > k. Drop "{s[l]}" and slide left by one.', arr(list(s), {'l': l, 'r': r}, rng=(l, r), marks={l: 'bad', r: 'active'}), mp('count', sorted(count.items())), k=k, maxFreq=maxf, best=res)
        count[s[l]] -= 1; l += 1
    res = max(res, r - l + 1)
    S.add(f'Window "{s[l:r+1]}": {r-l+1} − {maxf} = {r-l+1-maxf} ≤ k. Best = {res}.', arr(list(s), {'l': l, 'r': r}, rng=(l, r), marks={r: 'active'}), mp('count', sorted(count.items())), k=k, maxFreq=maxf, best=res)
S.add(f'Answer = {res} (e.g. "AABA" → change the B).', arr(list(s)), text('answer', res))
save('longest-repeating-character-replacement', 's = "AABABBA", k = 1', S)

# ---------- Permutation in String ----------
s1, s2 = 'ab', 'eidbaooo'
S = Steps(); need = {}
for c in s1: need[c] = need.get(c, 0) + 1
left = 0
S.add('count = letters s1 still needs. Each new char uses one; if a count goes negative, shrink from the left.', arr(list(s2)), mp('count', sorted(need.items())))
for right, c in enumerate(s2):
    need[c] = need.get(c, 0) - 1
    if need[c] < 0:
        dropped = []
        while need[c] < 0:
            need[s2[left]] += 1; dropped.append(s2[left]); left += 1
        S.add(f'"{c}" made a count negative: drop {", ".join(repr(x) for x in dropped)} from the left.', arr(list(s2), {'left': left, 'right': right}, rng=(left, right) if left <= right else None, marks={right: 'bad'}), mp('count', sorted(need.items()), {c: 'bad'}))
    else:
        S.add(f'Take "{c}" (count {need[c]}). Window "{s2[left:right+1]}".', arr(list(s2), {'left': left, 'right': right}, rng=(left, right), marks={right: 'active'}), mp('count', sorted(need.items()), {c: 'active'}))
    if right - left + 1 == len(s1):
        S.add(f'Window "{s2[left:right+1]}" has length {len(s1)} with no negative counts: a permutation. Return true.', arr(list(s2), {'left': left, 'right': right}, rng=(left, right), marks={i: 'found' for i in range(left, right + 1)}), mp('count', sorted(need.items())))
        break
save('permutation-in-string', 's1 = "ab", s2 = "eidbaooo"', S)

# ---------- Minimum Window Substring ----------
s, t = 'ADOBECODEBANC', 'ABC'
S = Steps(); tmap = {}
for c in t: tmap[c] = tmap.get(c, 0) + 1
need = len(tmap); have = 0; win = {}; left = 0; best = (10**9, 0)
S.add('Grow right until the window has every char of t (have == need), then shrink from the left while it stays valid.', arr(list(s)), mp('need', sorted(tmap.items())), have=0, need=need)
for right, c in enumerate(s):
    win[c] = win.get(c, 0) + 1
    got = c in tmap and win[c] == tmap[c]
    if got: have += 1
    if c in tmap:
        S.add(f'Add "{c}"' + (f': now have enough "{c}", have = {have}.' if got else '.'), arr(list(s), {'left': left, 'right': right}, rng=(left, right), marks={right: 'active'}), mp('window (t chars)', sorted((k, v) for k, v in win.items() if k in tmap)), have=have, need=need, best='' if best[0] > 99 else s[best[1]:best[1] + best[0]])
    while have == need:
        if right - left + 1 < best[0]:
            best = (right - left + 1, left)
        S.add(f'Valid window "{s[left:right+1]}" (length {right-left+1}). Best = "{s[best[1]:best[1]+best[0]]}". Shrink: drop "{s[left]}".', arr(list(s), {'left': left, 'right': right}, rng=(left, right), marks={left: 'compare'}), mp('window (t chars)', sorted((k, v) for k, v in win.items() if k in tmap)), have=have, need=need, best=s[best[1]:best[1] + best[0]])
        d = s[left]; win[d] -= 1
        if d in tmap and win[d] < tmap[d]: have -= 1
        left += 1
S.add(f'Smallest window = "{s[best[1]:best[1]+best[0]]}".', arr(list(s), marks={i: 'found' for i in range(best[1], best[1] + best[0])}), text('answer', s[best[1]:best[1] + best[0]]))
save('minimum-window-substring', 's = "ADOBECODEBANC", t = "ABC"', S)

# ---------- Sliding Window Maximum ----------
nums, k = [1, 3, -1, -3, 5, 3, 6, 7], 3
S = Steps(); dq = []; res = []
S.add('Deque holds indices with decreasing values. The front is always the window max.', arr(nums), st('deque (values)', [], horizontal=True), k=k)
for i, x in enumerate(nums):
    popped = []
    while dq and x > nums[dq[-1]]: popped.append(nums[dq.pop()])
    dq.append(i)
    out = ''
    if dq[0] <= i - k: out = f' Index {dq[0]} left the window: drop it from the front.'; dq.pop(0)
    lo = max(0, i - k + 1)
    if i >= k - 1: res.append(nums[dq[0]])
    cap = (f'{x} evicts smaller {popped} from the back. ' if popped else '') + f'Push {x}.' + out + (f' Window max = {nums[dq[0]]}.' if i >= k - 1 else '')
    S.add(cap, arr(nums, {'i': i}, rng=(lo, i), marks={dq[0]: 'good', i: 'active'} if dq[0] != i else {i: 'good'}), st('deque (values)', [nums[j] for j in dq], marks={0: 'good'}, horizontal=True), text('result', res), k=k)
save('sliding-window-maximum', 'nums = [1,3,-1,-3,5,3,6,7], k = 3', S)

# ---------- Valid Parentheses ----------
s = '([{}])[]'
S = Steps(); stack = []
pairs = {')': '(', ']': '[', '}': '{'}
S.add('Push openers. A closer must match the opener on top of the stack.', arr(list(s)), st('stack', []))
for i, c in enumerate(s):
    if c in '([{':
        stack.append(c)
        S.add(f'"{c}" opens: push.', arr(list(s), {'i': i}, marks={i: 'active'}), st('stack', stack, marks={len(stack) - 1: 'active'}))
    else:
        top = stack.pop()
        S.add(f'"{c}" closes and the top is "{top}": they match, pop.', arr(list(s), {'i': i}, marks={i: 'good'}), st('stack', stack))
S.add('The stack is empty at the end: valid.', arr(list(s), marks={i: 'good' for i in range(len(s))}), st('stack', []), text('answer', 'true'))
save('valid-parentheses', 's = "([{}])[]"', S)

# ---------- Min Stack (one stack, saved previous min) ----------
INF = '∞'
S = Steps(); stack = []; mn = math.inf
def show(m=None):
    return st('stack', [INF if v == math.inf else v for v in stack], marks=m)
S.add('One stack plus a min variable. Pushing a new minimum first saves the old min underneath it.', show(), min=INF)
for op, v in [('push', -2), ('push', 0), ('push', -3), ('getMin', None), ('pop', None), ('top', None), ('getMin', None)]:
    smin = INF if mn == math.inf else mn
    if op == 'push':
        if v <= mn:
            stack.append(mn); old = smin; mn = v; stack.append(v)
            S.add(f'push({v}): {v} ≤ min, so push the old min ({old}) first, then {v}. min = {v}.', show({len(stack) - 2: 'compare', len(stack) - 1: 'active'}), min=mn)
        else:
            stack.append(v)
            S.add(f'push({v}): not a new minimum, just push it.', show({len(stack) - 1: 'active'}), min=mn)
    elif op == 'pop':
        x = stack.pop()
        if x == mn:
            mn = stack.pop()
            S.add(f'pop(): removed {x}, which was the min, so pop again to restore the saved min {mn}.', show(), min=mn)
        else:
            S.add(f'pop(): removed {x}.', show(), min=mn)
    elif op == 'top':
        S.add(f'top() = {stack[-1]}.', show({len(stack) - 1: 'good'}), min=mn)
    else:
        S.add(f'getMin() = {mn}, read straight from the variable.', show(), min=mn)
save('min-stack', 'push(-2), push(0), push(-3), getMin, pop, top, getMin', S)

# ---------- Evaluate RPN ----------
tokens = ['2', '1', '+', '3', '*']
S = Steps(); stack = []
S.add('Numbers go on the stack; an operator pops the right operand first, then the left.', arr(tokens), st('stack', []))
for i, t in enumerate(tokens):
    if t in '+-*/':
        a = stack.pop(); b = stack.pop()
        r = {'+': b + a, '-': b - a, '*': b * a, '/': int(b / a)}[t]
        stack.append(r)
        S.add(f'"{t}": pop {a} (right) and {b} (left), push {b} {t} {a} = {r}.', arr(tokens, {'i': i}, marks={i: 'active'}), st('stack', stack, marks={len(stack) - 1: 'good'}))
    else:
        stack.append(int(t))
        S.add(f'{t} is a number: push.', arr(tokens, {'i': i}, marks={i: 'active'}), st('stack', stack, marks={len(stack) - 1: 'active'}))
S.add(f'One value left: the answer is {stack[0]}.', arr(tokens), text('answer', stack[0]))
save('evaluate-reverse-polish-notation', 'tokens = ["2","1","+","3","*"]', S)

# ---------- Generate Parentheses (n = 2) ----------
n = 2
S = Steps(); res = []
def bt(cur, o, c):
    if o == n and c == n:
        res.append(cur)
        S.add(f'"{cur}" uses all {n} pairs: add it to the results.', text('current', cur), text('results', res), open=o, close=c)
        return
    if o < n:
        S.add(f'open < n: add "(" → "{cur}("', text('current', cur + '('), text('results', res), open=o + 1, close=c)
        bt(cur + '(', o + 1, c)
    if c < o:
        S.add(f'close < open: add ")" → "{cur})"', text('current', cur + ')'), text('results', res), open=o, close=c + 1)
        bt(cur + ')', o, c + 1)
S.add('Build the string one char at a time; only make moves that keep it valid.', text('current', '""'), text('results', res), open=0, close=0)
bt('', 0, 0)
S.add(f'All {len(res)} valid strings found.', text('results', res))
save('generate-parentheses', 'n = 2', S)

# ---------- Daily Temperatures ----------
t = [73, 74, 75, 71, 69, 72, 76, 73]
S = Steps(); stack = []; res = [0] * len(t)
S.add('The stack is a waiting list of colder days. A warmer day resolves everyone colder than it.', arr(t), st('stack (indices)', []), arr(res, label='answer'))
for i, x in enumerate(t):
    resolved = []
    while stack and t[stack[-1]] < x:
        j = stack.pop(); res[j] = i - j; resolved.append(j)
    stack.append(i)
    cap = (f'{x} is warmer than day(s) {resolved}: their wait = {i} − index. ' if resolved else f'{x} resolves nobody. ') + f'Push day {i}.'
    S.add(cap, arr(t, {'i': i}, marks={**{j: 'good' for j in resolved}, i: 'active'}), st('stack (indices)', [f'{j}:{t[j]}' for j in stack]), arr(res, label='answer', marks={j: 'good' for j in resolved}))
S.add('Days still waiting never get warmer: they stay 0.', arr(t), arr(res, label='answer'))
save('daily-temperatures', 'temperatures = [73,74,75,71,69,72,76,73]', S)

# ---------- Car Fleet (counting sort by position) ----------
target, pos, speed = 12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]
time = [0.0] * (target + 1)
for p_, s_ in zip(pos, speed): time[p_] = (target - p_) / s_
fmt = lambda v: '' if v == 0 else (str(int(v)) if v == int(v) else f'{v:.2g}')
cells = [fmt(v) for v in time]
S = Steps(); fleets = 0; cur = 0.0
S.add('time[p] = hours to reach the target for the car at position p. Walk from the target backwards.', arr(cells, label='arrival time by position'), fleets=0, current=0)
for p_ in range(target, -1, -1):
    if time[p_] == 0: continue
    if time[p_] > cur:
        fleets += 1; cur = time[p_]
        S.add(f'Car at {p_} arrives at {fmt(time[p_])} h, later than the fleet ahead: it leads a new fleet.', arr(cells, {'p': p_}, label='arrival time by position', marks={p_: 'good'}), fleets=fleets, current=fmt(cur))
    else:
        S.add(f'Car at {p_} would arrive at {fmt(time[p_])} h, not later than {fmt(cur)}: it catches up and joins that fleet.', arr(cells, {'p': p_}, label='arrival time by position', marks={p_: 'muted'}), fleets=fleets, current=fmt(cur))
S.add(f'{fleets} fleets arrive.', arr(cells, label='arrival time by position'), text('answer', fleets))
save('car-fleet', 'target = 12, position = [10,8,0,5,3], speed = [2,4,1,1,3]', S)

# ---------- Largest Rectangle in Histogram ----------
h = [2, 1, 5, 6, 2, 3]
S = Steps(); stack = []; best = 0; n = len(h)
S.add('Keep an increasing stack. When a bar is shorter, it is the "next smaller" for the bars it pops.', arr(h, bars=True), st('stack (indices)', []), best=0)
for i in range(n + 1):
    cur = 0 if i == n else h[i]
    while stack and cur <= h[stack[-1]]:
        c = stack.pop(); pse = stack[-1] if stack else -1
        area = (i - pse - 1) * h[c]; best = max(best, area)
        S.add(f'{"End of array" if i == n else f"Bar {i} ({cur})"} ≤ bar {c} ({h[c]}): pop {c}. Width = {i} − {pse} − 1 = {i - pse - 1}, area {area}.', arr(h, {'i': i} if i < n else None, bars=True, rng=(pse + 1, i - 1), marks={c: 'active'}), st('stack (indices)', stack), best=best)
    if i < n:
        stack.append(i)
        S.add(f'Push bar {i} ({h[i]}).', arr(h, {'i': i}, bars=True, marks={i: 'compare'}), st('stack (indices)', stack), best=best)
S.add(f'Largest rectangle = {best}.', arr(h, bars=True, rng=(2, 3)), text('answer', best))
save('largest-rectangle-in-histogram', 'heights = [2,1,5,6,2,3]', S)

# ---------- Binary Search ----------
nums, target = [-1, 0, 3, 5, 9, 12], 9
S = Steps(); lo, hi = 0, len(nums) - 1
S.add('Compare the middle with the target and discard the half that cannot contain it.', arr(nums, {'low': lo, 'high': hi}, rng=(lo, hi)), target=target)
while lo <= hi:
    mid = lo + (hi - lo) // 2
    if nums[mid] == target:
        S.add(f'nums[{mid}] = {nums[mid]} = target. Return {mid}.', arr(nums, {'mid': mid}, marks={mid: 'found'}), target=target); break
    if nums[mid] < target:
        S.add(f'nums[{mid}] = {nums[mid]} < {target}: the target is to the right. low = {mid + 1}.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={mid: 'compare'}), target=target); lo = mid + 1
    else:
        S.add(f'nums[{mid}] = {nums[mid]} > {target}: the target is to the left. high = {mid - 1}.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={mid: 'compare'}), target=target); hi = mid - 1
save('binary-search', 'nums = [-1,0,3,5,9,12], target = 9', S)

# ---------- Search a 2D Matrix ----------
M = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]
target = 16; m, n = 3, 4
S = Steps(); lo, hi = 0, m * n - 1
S.add('Treat the matrix as one sorted array of m·n cells: index → (index / n, index % n).', grid(M), target=target, low=lo, high=hi)
while lo <= hi:
    mid = (lo + hi) // 2; r, c = divmod(mid, n); v = M[r][c]
    marks = {(i // n, i % n): 'window' for i in range(lo, hi + 1)}
    if v == target:
        marks[(r, c)] = 'found'
        S.add(f'mid = {mid} → ({r},{c}) = {v}. Found it.', grid(M, marks), target=target, low=lo, mid=mid, high=hi); break
    marks[(r, c)] = 'compare'
    if v < target:
        S.add(f'mid = {mid} → ({r},{c}) = {v} < {target}: low = {mid + 1}.', grid(M, marks), target=target, low=lo, mid=mid, high=hi); lo = mid + 1
    else:
        S.add(f'mid = {mid} → ({r},{c}) = {v} > {target}: high = {mid - 1}.', grid(M, marks), target=target, low=lo, mid=mid, high=hi); hi = mid - 1
save('search-a-2d-matrix', 'matrix 3×4, target = 16', S)

# ---------- Koko Eating Bananas ----------
piles, h = [3, 6, 7, 11], 8
S = Steps(); lo, hi = 1, max(piles)
speeds = list(range(1, hi + 1))
hours = lambda k: sum((p + k - 1) // k for p in piles)
S.add(f'Binary-search the speed k between 1 and the biggest pile ({hi}). Faster speed → fewer hours.', arr(speeds, rng=(0, hi - 1), label='speed k', indices=False), h=h)
while lo <= hi:
    mid = (lo + hi) // 2; hr = hours(mid)
    detail = ' + '.join(str((p + mid - 1) // mid) for p in piles)
    if hr <= h:
        S.add(f'k = {mid}: {detail} = {hr} h ≤ {h}. It works, so try slower: high = {mid - 1}.', arr(speeds, {'mid': mid - 1}, rng=(lo - 1, hi - 1), label='speed k', marks={mid - 1: 'good'}, indices=False), h=h, low=lo, high=hi)
        hi = mid - 1
    else:
        S.add(f'k = {mid}: {detail} = {hr} h > {h}. Too slow: low = {mid + 1}.', arr(speeds, {'mid': mid - 1}, rng=(lo - 1, hi - 1), label='speed k', marks={mid - 1: 'bad'}, indices=False), h=h, low=lo, high=hi)
        lo = mid + 1
S.add(f'low = {lo} is the smallest speed that works.', arr(speeds, label='speed k', marks={lo - 1: 'found'}, indices=False), text('answer', lo))
save('koko-eating-bananas', 'piles = [3,6,7,11], h = 8', S)

# ---------- Find Minimum in Rotated Sorted Array ----------
nums = [4, 5, 6, 7, 0, 1, 2]
S = Steps(); lo, hi, ans = 0, len(nums) - 1, nums[0]
S.add('One half around mid is always sorted; its first element is its minimum.', arr(nums, {'low': lo, 'high': hi}, rng=(lo, hi)), ans=ans)
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[lo] <= nums[mid]:
        ans = min(ans, nums[lo])
        S.add(f'nums[low] {nums[lo]} ≤ nums[mid] {nums[mid]}: left half sorted, its min is {nums[lo]}. Search right.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={**{i: 'done' for i in range(lo, mid + 1)}, lo: 'compare'}), ans=ans)
        lo = mid + 1
    else:
        ans = min(ans, nums[mid])
        S.add(f'nums[low] {nums[lo]} > nums[mid] {nums[mid]}: right half sorted, its min is {nums[mid]}. Search left.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={**{i: 'done' for i in range(mid, hi + 1)}, mid: 'compare'}), ans=ans)
        hi = mid - 1
S.add(f'Minimum = {ans}.', arr(nums, marks={nums.index(ans): 'found'}), text('answer', ans))
save('find-minimum-in-rotated-sorted-array', 'nums = [4,5,6,7,0,1,2]', S)

# ---------- Search in Rotated Sorted Array ----------
nums, target = [4, 5, 6, 7, 0, 1, 2], 0
S = Steps(); lo, hi = 0, len(nums) - 1
S.add('Find the sorted half, then check whether the target lies inside it.', arr(nums, {'low': lo, 'high': hi}, rng=(lo, hi)), target=target)
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] == target:
        S.add(f'nums[{mid}] = {target}. Found at {mid}.', arr(nums, {'mid': mid}, marks={mid: 'found'}), target=target); break
    if nums[lo] <= nums[mid]:
        inside = nums[lo] <= target < nums[mid]
        S.add(f'Left half [{nums[lo]}..{nums[mid]}] is sorted. Target {"is" if inside else "is not"} inside it: search {"left" if inside else "right"}.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={i: 'window' if inside else 'muted' for i in range(lo, mid)} | {mid: 'compare'}), target=target)
        if inside: hi = mid - 1
        else: lo = mid + 1
    else:
        inside = nums[mid] < target <= nums[hi]
        S.add(f'Right half [{nums[mid]}..{nums[hi]}] is sorted. Target {"is" if inside else "is not"} inside it: search {"right" if inside else "left"}.', arr(nums, {'low': lo, 'mid': mid, 'high': hi}, rng=(lo, hi), marks={i: 'window' if inside else 'muted' for i in range(mid + 1, hi + 1)} | {mid: 'compare'}), target=target)
        if inside: lo = mid + 1
        else: hi = mid - 1
save('search-in-rotated-sorted-array', 'nums = [4,5,6,7,0,1,2], target = 0', S)

# ---------- Time Based Key-Value Store ----------
S = Steps(); store = []
S.add('Each key keeps a list of (time, value). set() appends, so the list stays sorted by time.', arr([], label='foo'))
for t_, v in [(1, 'bar'), (4, 'bar2'), (7, 'bar3')]:
    store.append((t_, v))
    S.add(f'set("foo", "{v}", {t_}): append.', arr([f'{a}:{b}' for a, b in store], label='foo  (time:value)', marks={len(store) - 1: 'active'}))
for q in [5, 0]:
    lo, hi, res = 0, len(store) - 1, ''
    while lo <= hi:
        mid = (lo + hi) // 2
        if store[mid][0] <= q:
            res = store[mid][1]
            S.add(f'get("foo", {q}): time {store[mid][0]} ≤ {q}, a candidate ("{res}"). Look right for a later one.', arr([f'{a}:{b}' for a, b in store], {'mid': mid}, rng=(lo, hi), label='foo  (time:value)', marks={mid: 'good'}), answer=f'"{res}"')
            lo = mid + 1
        else:
            S.add(f'get("foo", {q}): time {store[mid][0]} > {q}, too late. Look left.', arr([f'{a}:{b}' for a, b in store], {'mid': mid}, rng=(lo, hi), label='foo  (time:value)', marks={mid: 'bad'}), answer=f'"{res}"')
            hi = mid - 1
    S.add(f'get("foo", {q}) returns "{res}".', arr([f'{a}:{b}' for a, b in store], label='foo  (time:value)'), text('answer', f'"{res}"'))
save('time-based-key-value-store', 'set foo at times 1, 4, 7; get at 5 and 0', S)

# ---------- Median of Two Sorted Arrays ----------
a, b = [1, 3, 8], [7, 9, 10, 11]
m, n = len(a), len(b); half = (m + n + 1) // 2
S = Steps(); lo, hi = 0, m
S.add(f'Binary-search how many elements to take from the shorter array (i); take j = {half} − i from the other. Left parts hold half the elements.', arr(a, label='a (shorter)'), arr(b, label='b'), half=half)
while lo <= hi:
    i = (lo + hi) // 2; j = half - i
    aL = a[i - 1] if i > 0 else '-∞'; aR = a[i] if i < m else '∞'
    bL = b[j - 1] if j > 0 else '-∞'; bR = b[j] if j < n else '∞'
    ma = {x: 'window' for x in range(i)}; mb = {x: 'window' for x in range(j)}
    def le(x, y):
        if x == '-∞' or y == '∞': return True
        if x == '∞' or y == '-∞': return False
        return x <= y
    if le(aL, bR) and le(bL, aR):
        lefts = [x for x in (aL, bL) if x != '-∞']; rights = [x for x in (aR, bR) if x != '∞']
        med = max(lefts) if (m + n) % 2 else (max(lefts) + min(rights)) / 2
        S.add(f'i = {i}, j = {j}: aL {aL} ≤ bR {bR} and bL {bL} ≤ aR {aR}. Valid cut. Total is {"odd" if (m+n)%2 else "even"}, so the median is {med}.', arr(a, label='a (shorter)', marks=ma), arr(b, label='b', marks=mb), i=i, j=j, median=med)
        break
    if not le(aL, bR):
        S.add(f'i = {i}, j = {j}: aL {aL} > bR {bR}, too many from a. high = {i - 1}.', arr(a, label='a (shorter)', marks={**ma, i - 1: 'bad'}), arr(b, label='b', marks=mb), i=i, j=j)
        hi = i - 1
    else:
        S.add(f'i = {i}, j = {j}: bL {bL} > aR {aR}, too few from a. low = {i + 1}.', arr(a, label='a (shorter)', marks=ma), arr(b, label='b', marks={**mb, j - 1: 'bad'}), i=i, j=j)
        lo = i + 1
save('median-of-two-sorted-arrays', 'a = [1,3,8], b = [7,9,10,11]', S)
