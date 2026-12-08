"""Second walkthroughs: 1-D DP, 2-D DP, Greedy, Intervals, Math & Geometry, Bit Manipulation."""
import heapq
from vlib import Steps, arr, mp, st, text, grid, intervals, save

def memo_row(memo, n, active=None, hits=(), label='memo'):
    items = ['·' if memo.get(i) is None else memo[i] for i in range(n)]
    m = {i: 'done' for i in range(n) if memo.get(i) is not None}
    for h in hits: m[h] = 'window'
    if active is not None: m[active] = 'active'
    return arr(items, marks=m, label=label)

# ---------------------------------------------------------------- Climbing Stairs: memoised recursion
n = 5; memo = {0: 1, 1: 1}; S = Steps(); stack = []
S.add('ways(n) = ways(n−1) + ways(n−2). Recurse from the top, but cache every answer so each is computed once.', memo_row(memo, n + 1), text('call stack', ['ways(5)']))
S.add('ways(5) → ways(4) → ways(3) → ways(2) → ways(1): the first calls dive straight down the n − 1 branch.', memo_row(memo, n + 1), text('call stack', [f'ways({i})' for i in range(5, 0, -1)]))
for i in range(2, n + 1):
    memo[i] = memo[i - 1] + memo[i - 2]
    hit = i - 2 >= 2
    S.add(f'ways({i}) = ways({i - 1}) + ways({i - 2}) = {memo[i - 1]} + {memo[i - 2]} = {memo[i]}' + (f'. ways({i - 2}) came straight from the cache.' if hit else '.'), memo_row(memo, n + 1, i, [i - 2] if hit else []), text('call stack', [f'ways({j})' for j in range(5, i - 1, -1)]))
S.add('8 ways. Without the cache this is a Fibonacci-shaped tree with ~2ⁿ calls; with it, n.', memo_row(memo, n + 1, None, ()), answer=8)
save('climbing-stairs', 'n = 5', S, approach='Memoised recursion')

# ---------------------------------------------------------------- House Robber: memoised recursion
nums = [2, 7, 9, 3, 1]; memo = {}; S = Steps()
S.add('best(i) = most money from houses 0..i = max(skip i → best(i−1), rob i → nums[i] + best(i−2)). Start at the last house.', arr(nums, label='money'), memo_row(memo, 5))
def best(i, trail):
    if i < 0: return 0
    if i in memo: return memo[i]
    a = best(i - 1, trail); b_cached = (i - 2) in memo; b = best(i - 2, trail)
    memo[i] = max(a, nums[i] + b)
    S.add(f'best({i}) = max(best({i - 1}) = {a}, {nums[i]} + best({i - 2}) = {nums[i] + b}) = {memo[i]}' + (f' (best({i - 2}) was cached)' if b_cached and i - 2 >= 0 else '') + '.', arr(nums, {'i': i}, marks={i: 'active'}, label='money'), memo_row(memo, 5, i, [i - 2] if b_cached and i >= 2 else []))
    return memo[i]
best(4, [])
S.add(f'Answer best(4) = {memo[4]}. Each best(i) computed once: O(n) time, O(n) memo + stack.', arr(nums, marks={0: 'found', 2: 'found', 4: 'found'}, label='money'), memo_row(memo, 5))
save('house-robber', 'nums = [2,7,9,3,1]', S, approach='Memoised recursion')

# ---------------------------------------------------------------- Coin Change: memoised recursion
coins, amt = [1, 3, 4], 6; memo = {0: 0}; S = Steps()
S.add('f(a) = fewest coins for a = 1 + min over coins c of f(a − c). Start from f(6); cache each result.', memo_row(memo, amt + 1, label='memo f(a)'))
def f(a):
    if a in memo: return memo[a]
    parts = []
    for c in coins:
        if c <= a:
            cached = (a - c) in memo
            parts.append((c, f(a - c), cached))
    memo[a] = 1 + min(v for _, v, _ in parts)
    hits = [a - c for c, _, ch in parts if ch]
    S.add(f'f({a}) = 1 + min(' + ', '.join(f'f({a - c}){"*" if ch else ""}' for c, _, ch in parts) + f') = {memo[a]}.' + (' (* = cache hit)' if hits else ''), memo_row(memo, amt + 1, a, hits, label='memo f(a)'))
    return memo[a]
f(amt)
S.add(f'f(6) = {memo[6]} (3 + 3). Each amount solved once: O(amount × coins).', memo_row(memo, amt + 1, label='memo f(a)'), answer=memo[6])
save('coin-change', 'coins = [1,3,4], amount = 6', S, approach='Memoised recursion')

# ---------------------------------------------------------------- Decode Ways: memoised recursion
s = '226'; n = len(s); memo = {n: 1}; S = Steps()
S.add('f(i) = ways to decode s[i..]: take one digit (if not 0) → f(i+1); take two digits (if 10..26) → f(i+2). f(3) = 1.', arr(list(s)), memo_row(memo, n + 1, label='memo f(i)'))
def dw(i):
    if i in memo: return memo[i]
    if s[i] == '0': memo[i] = 0; return 0
    one = dw(i + 1); total = one; desc = f'"{s[i]}" → f({i + 1}) = {one}'
    if i + 1 < n and 10 <= int(s[i:i + 2]) <= 26:
        cached = (i + 2) in memo; two = dw(i + 2); total += two
        desc += f'; "{s[i:i + 2]}" → f({i + 2}) = {two}' + (' (cached)' if cached else '')
    memo[i] = total
    S.add(f'f({i}): {desc}. Total {total}.', arr(list(s), rng=(i, n - 1), marks={i: 'active'}), memo_row(memo, n + 1, i, label='memo f(i)'))
    return total
dw(0)
S.add(f'f(0) = {memo[0]}: "2 2 6", "22 6", "2 26".', memo_row(memo, n + 1, label='memo f(i)'), answer=memo[0])
save('decode-ways', 's = "226"', S, approach='Memoised recursion')

# ---------------------------------------------------------------- Word Break: memoised recursion (a failing case)
s = 'catsandog'; words = ['cats', 'dog', 'sand', 'and', 'cat']; memo = {}; S = Steps()
S.add('f(start) = can s[start..] be split? Try every word that matches at start. A cached false stops repeated dead ends.', arr(list(s), indices=True), text('dictionary', words))
def wb(i):
    if i == len(s): return True
    if i in memo:
        S.add(f'f({i}) was already computed: {str(memo[i]).lower()}. Reuse it instead of re-exploring "{s[i:]}".', arr(list(s), rng=(i, len(s) - 1), marks={i: 'window'}), text('memo', {str(k): v for k, v in memo.items()}))
        return memo[i]
    for w in words:
        if s.startswith(w, i):
            S.add(f'At {i}: "{w}" matches. Try f({i + len(w)}).', arr(list(s), rng=(i, i + len(w) - 1), marks={j: 'good' for j in range(i, i + len(w))}), text('memo', {str(k): v for k, v in memo.items()}))
            if wb(i + len(w)):
                memo[i] = True; return True
    memo[i] = False
    S.add(f'No word leads to a full split from {i}: f({i}) = false (cached).', arr(list(s), rng=(i, len(s) - 1), marks={i: 'bad'}), text('memo', {str(k): v for k, v in memo.items()}))
    return False
wb(0)
S.add('f(0) = false. Each start index is solved once: O(n · words · L).', arr(list(s)), text('memo', {str(k): v for k, v in memo.items()}), answer='false')
save('word-break', 's = "catsandog", wordDict = ["cats","dog","sand","and","cat"]', S, approach='Memoised recursion')

# ---------------------------------------------------------------- LIS: O(n²) DP
nums = [10, 9, 2, 5, 3, 7, 101, 18]; n = len(nums); dp = [1] * n; S = Steps()
S.add('dp[i] = length of the longest increasing subsequence ending at i. Start every dp at 1 (the number alone).', arr(nums, label='nums'), arr(['·'] * n, label='dp'))
for i in range(n):
    prev = [j for j in range(i) if nums[j] < nums[i]]
    if prev:
        j = max(prev, key=lambda x: dp[x]); dp[i] = dp[j] + 1
        S.add(f'{nums[i]}: smaller earlier values at {prev}; best dp is {dp[j]} (at {j}). dp[{i}] = {dp[i]}.', arr(nums, {'i': i}, marks={**{p: 'window' for p in prev}, i: 'active'}, label='nums'), arr(dp[:i + 1] + ['·'] * (n - i - 1), marks={j: 'good', i: 'active'}, label='dp'))
    else:
        S.add(f'{nums[i]}: nothing smaller before it. dp[{i}] = 1.', arr(nums, {'i': i}, marks={i: 'active'}, label='nums'), arr(dp[:i + 1] + ['·'] * (n - i - 1), marks={i: 'active'}, label='dp'))
S.add(f'Answer = max(dp) = {max(dp)}. O(n²): each i scans everything before it.', arr(nums, label='nums'), arr(dp, marks={i: 'found' for i in range(n) if dp[i] == max(dp)}, label='dp'))
save('longest-increasing-subsequence', 'nums = [10,9,2,5,3,7,101,18]', S, approach='O(n²) DP')

# ---------------------------------------------------------------- Longest Palindromic Substring: DP table
s = 'babad'; n = len(s); pal = [[None] * n for _ in range(n)]; best = (0, 0); S = Steps()
cells = lambda: [['' if j < i else ('·' if pal[i][j] is None else ('T' if pal[i][j] else 'F')) for j in range(n)] for i in range(n)]
S.add('pal[i][j] = is s[i..j] a palindrome? = s[i] == s[j] and (length ≤ 3 or pal[i+1][j−1]). Fill from the bottom row up.', arr(list(s)), grid(cells(), label='pal (row i, col j)'))
for i in range(n - 1, -1, -1):
    for j in range(i, n):
        pal[i][j] = s[i] == s[j] and (j - i < 3 or pal[i + 1][j - 1])
        if pal[i][j] and j - i > best[1] - best[0]: best = (i, j)
    S.add(f'Row i = {i}: palindromes starting at "{s[i]}": ' + ', '.join(f'"{s[i:j + 1]}"' for j in range(i, n) if pal[i][j]) + '.', arr(list(s), rng=best), grid(cells(), {**{(i, j): 'good' for j in range(i, n) if pal[i][j]}, **{(i, j): 'muted' for j in range(i, n) if not pal[i][j]}}, label='pal (row i, col j)'), best=f'"{s[best[0]:best[1] + 1]}"')
S.add(f'Longest true cell: "{s[best[0]:best[1] + 1]}" ("bab" is equally long). O(n²) time and O(n²) memory; expanding around centres needs no table.', arr(list(s), rng=best, marks={k: 'found' for k in range(best[0], best[1] + 1)}), grid(cells(), {best: 'found'}, label='pal (row i, col j)'))
save('longest-palindromic-substring', 's = "babad"', S, approach='DP table')

# ---------------------------------------------------------------- Unique Paths: one row
m, n = 3, 5; row = [1] * n; S = Steps()
S.add('Keep one row. Before an update, row[c] holds the cell ABOVE; row[c−1] has just become the cell to the LEFT.', arr(row, label='row 0'))
for r in range(1, m):
    for c in range(1, n): row[c] += row[c - 1]
    S.add(f'Row {r}: row[c] += row[c−1] for c = 1..{n - 1} → {row}.', arr(row, marks={c: 'active' for c in range(1, n)}, label=f'row {r}'))
S.add(f'Bottom-right = {row[-1]}. Same answer as the full table with O(n) memory.', arr(row, marks={n - 1: 'found'}, label=f'row {m - 1}'), answer=row[-1])
save('unique-paths', 'm = 3, n = 5', S, approach='One row')

# ---------------------------------------------------------------- LCS: memoised recursion
a, b = 'abcde', 'ace'; memo = {}; S = Steps(); hits = [0]
cells = lambda: [[('·' if (i, j) not in memo else memo[(i, j)]) for j in range(len(b))] for i in range(len(a))]
S.add('f(i, j) = LCS of a[i..] and b[j..]. Match → 1 + f(i+1, j+1); else max(f(i+1, j), f(i, j+1)). Cache by (i, j).', grid(cells(), label='memo (rows abcde, cols ace)'))
def lcs(i, j):
    if i == len(a) or j == len(b): return 0
    if (i, j) in memo:
        hits[0] += 1; return memo[(i, j)]
    if a[i] == b[j]:
        memo[(i, j)] = 1 + lcs(i + 1, j + 1); why = f'"{a[i]}" == "{b[j]}": 1 + f({i + 1},{j + 1})'
    else:
        x = lcs(i + 1, j); y = lcs(i, j + 1); memo[(i, j)] = max(x, y); why = f'"{a[i]}" ≠ "{b[j]}": max({x}, {y})'
    S.add(f'f({i},{j}) = {why} = {memo[(i, j)]}.', grid(cells(), {(i, j): 'active'}, label='memo (rows abcde, cols ace)'), cache_hits=hits[0])
    return memo[(i, j)]
lcs(0, 0)
S.add(f'f(0,0) = {memo[(0, 0)]}. Only reachable states are computed; {hits[0]} lookup{"" if hits[0] == 1 else "s"} answered from the cache.', grid(cells(), {(0, 0): 'found'}, label='memo (rows abcde, cols ace)'), answer=memo[(0, 0)])
save('longest-common-subsequence', 'text1 = "abcde", text2 = "ace"', S, approach='Memoised recursion')

# ---------------------------------------------------------------- Coin Change II: 2-D table
coins, amt = [1, 2, 5], 5; k = len(coins)
dp = [[1] + [0] * amt for _ in range(k + 1)]
for a_ in range(1, amt + 1): dp[0][a_] = 0
S = Steps()
S.add('dp[i][a] = ways to make a using only the first i coins. Row 0 (no coins): only amount 0 can be made.', grid(dp, label='rows: no coins, +1, +2, +5 · cols: 0..5'))
for i in range(1, k + 1):
    c = coins[i - 1]
    for a_ in range(1, amt + 1):
        dp[i][a_] = dp[i - 1][a_] + (dp[i][a_ - c] if a_ >= c else 0)
    S.add(f'Allow coin {c}: dp[{i}][a] = dp[{i - 1}][a] (never use it) + dp[{i}][a − {c}] (use it at least once).', grid(dp, {(i, a_): 'active' for a_ in range(1, amt + 1)}, label='rows: no coins, +1, +2, +5 · cols: 0..5'))
S.add(f'dp[3][5] = {dp[k][amt]}. The 1-D version keeps just one of these rows.', grid(dp, {(k, amt): 'found'}, label='rows: no coins, +1, +2, +5 · cols: 0..5'), answer=dp[k][amt])
save('coin-change-ii', 'amount = 5, coins = [1,2,5]', S, approach='2-D table')

# ---------------------------------------------------------------- Target Sum: memoised recursion
nums, target = [1, 1, 1, 1, 1], 3; nn = len(nums); memo = {}; S = Steps(); hits = [0]
cols = list(range(-nn, nn + 1))
cells = lambda: [[('·' if (i, s_) not in memo else memo[(i, s_)]) for s_ in cols] for i in range(nn)]
S.add('f(i, sum) = ways to finish from index i with the running sum so far. Cache by (i, sum). Columns are sums −5..5.', grid(cells(), label='memo (rows i, cols sum)'))
def ts(i, s_):
    if i == nn: return 1 if s_ == target else 0
    if (i, s_) in memo:
        hits[0] += 1; return memo[(i, s_)]
    x = ts(i + 1, s_ + nums[i]); y = ts(i + 1, s_ - nums[i]); memo[(i, s_)] = x + y
    if i <= 2:
        S.add(f'f({i}, {s_}) = f({i + 1}, {s_ + 1}) + f({i + 1}, {s_ - 1}) = {x} + {y} = {x + y}.', grid(cells(), {(i, cols.index(s_)): 'active'}, label='memo (rows i, cols sum)'), cache_hits=hits[0])
    return x + y
ts(0, 0)
S.add(f'f(0, 0) = {memo[(0, 0)]}. Only {len(memo)} states instead of 2⁵ = 32 sign choices; {hits[0]} were cache hits.', grid(cells(), {(0, cols.index(0)): 'found'}, label='memo (rows i, cols sum)'), answer=memo[(0, 0)])
save('target-sum', 'nums = [1,1,1,1,1], target = 3', S, approach='Memoised recursion')

# ---------------------------------------------------------------- Longest Increasing Path: topological peel
M = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]; R, C = 3, 3
D4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
inb = lambda r, c: 0 <= r < R and 0 <= c < C
out = [[sum(1 for dr, dc in D4 if inb(r + dr, c + dc) and M[r + dr][c + dc] > M[r][c]) for c in range(C)] for r in range(R)]
S = Steps(); layer = [(r, c) for r in range(R) for c in range(C) if out[r][c] == 0]; removed = []; layers = 0
S.add('out[r][c] = how many neighbours are bigger. Cells with 0 are peaks: every increasing path ends at one.', grid(M, label='matrix'), grid(out, label='bigger neighbours'))
while layer:
    layers += 1; removed += layer; nxt = []
    for r, c in layer:
        for dr, dc in D4:
            a_, b_ = r + dr, c + dc
            if inb(a_, b_) and M[a_][b_] < M[r][c]:
                out[a_][b_] -= 1
                if out[a_][b_] == 0: nxt.append((a_, b_))
    S.add(f'Layer {layers}: peel {", ".join(str(M[r][c]) for r, c in layer)}. Smaller neighbours lose a bigger neighbour; any that reach 0 form the next layer.', grid(M, {**{p: 'done' for p in removed}, **{p: 'active' for p in layer}}, label='matrix'), grid(out, {p: 'active' for p in nxt}, label='bigger neighbours'), layers=layers)
    layer = nxt
S.add(f'{layers} layers peeled, so the longest increasing path has {layers} cells (1 → 2 → 6 → 9).', grid(M, {(2, 1): 'found', (2, 0): 'found', (1, 0): 'found', (0, 0): 'found'}, label='matrix'), answer=layers)
save('longest-increasing-path-in-a-matrix', 'matrix = [[9,9,4],[6,6,8],[2,1,1]]', S, approach='Topological sort (peel by layers)')

# ---------------------------------------------------------------- Maximum Subarray: divide and conquer
nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]; S = Steps()
S.add('Split in half. The best subarray is entirely left, entirely right, or crosses the middle (best suffix of left + best prefix of right).', arr(nums))
def solve(l, r):
    if l == r: return nums[l]
    m = (l + r) // 2
    L = solve(l, m); Rr = solve(m + 1, r)
    s_ = 0; lb = -10 ** 9
    for i in range(m, l - 1, -1): s_ += nums[i]; lb = max(lb, s_)
    s_ = 0; rb = -10 ** 9
    for i in range(m + 1, r + 1): s_ += nums[i]; rb = max(rb, s_)
    best = max(L, Rr, lb + rb)
    if r - l >= 2:
        cross = f'{lb} + {rb}' if rb >= 0 else f'{lb} − {-rb}'
        S.add(f'[{l}..{r}]: best left {L}, best right {Rr}, crossing {cross} = {lb + rb} → {best}.', arr(nums, {'mid': m}, rng=(l, r), marks={m: 'active'}), best=best)
    return best
ans = solve(0, len(nums) - 1)
S.add(f'Whole array: {ans} ([4,−1,2,1] crosses the middle). O(n log n); Kadane does it in one pass.', arr(nums, rng=(3, 6), marks={i: 'found' for i in range(3, 7)}), best=ans)
save('maximum-subarray', 'nums = [-2,1,-3,4,-1,2,1,-5,4]', S, approach='Divide and conquer')

# ---------------------------------------------------------------- Jump Game: greedy max reach
nums = [3, 2, 1, 0, 4]; reach = 0; S = Steps()
S.add('Walk left to right, tracking the furthest index reachable so far. If i ever passes it, i is unreachable.', arr(nums), reach=0)
for i, x in enumerate(nums):
    if i > reach:
        S.add(f'i = {i} > reach {reach}: you can never get here. Return false.', arr(nums, {'i': i, 'reach': reach}, rng=(0, reach), marks={i: 'bad'}), reach=reach); break
    reach = max(reach, i + x)
    S.add(f'i = {i}: reach = max(reach, {i} + {x}) = {reach}.', arr(nums, {'i': i, 'reach': min(reach, 4)}, rng=(0, min(reach, 4)), marks={i: 'active'}), reach=reach)
save('jump-game', 'nums = [3,2,1,0,4]', S, approach='Greedy max reach')

# ---------------------------------------------------------------- Valid Parenthesis String: two stacks
s = '(*))'; op = []; sr = []; S = Steps(); ok = True
S.add('Push the INDEX of every "(" and "*". A ")" closes the latest "(" if there is one, otherwise a "*".', arr(list(s)), st('open', []), st('star', []))
for i, ch in enumerate(s):
    if ch == '(': op.append(i); msg = f'"(" at {i}: push.'
    elif ch == '*': sr.append(i); msg = f'"*" at {i}: push.'
    elif op: j = op.pop(); msg = f'")" at {i}: close the "(" at {j}.'
    elif sr: j = sr.pop(); msg = f'")" at {i}: no "(" left, so the "*" at {j} acts as "(".'
    else: msg = f'")" at {i} has nothing to close: false.'; ok = False
    S.add(msg, arr(list(s), {'i': i}, marks={i: 'active'}), st('open', op), st('star', sr))
    if not ok: break
S.add('Both stacks handled every ")"; no "(" is left over. Valid.', arr(list(s), marks={k: 'found' for k in range(len(s))}), st('open', op), st('star', sr), answer='true')
save('valid-parenthesis-string', 's = "(*))"', S, approach='Two stacks of indices')

# ---------------------------------------------------------------- Meeting Rooms II: min-heap of end times
ivs = sorted([(0, 30), (5, 10), (15, 20)]); h = []; S = Steps()
S.add('Sort by start. The heap holds the end time of every room in use; its top frees up first.', intervals(ivs), st('heap of end times', []))
for i, (a_, b_) in enumerate(ivs):
    if h and h[0] <= a_:
        e = heapq.heappop(h); heapq.heappush(h, b_)
        S.add(f'[{a_},{b_}] starts at {a_}; the room ending at {e} is free. Reuse it (pop {e}, push {b_}).', intervals(ivs, {i: 'active'}, cursor=a_), st('heap of end times', sorted(h)), rooms=len(h))
    else:
        heapq.heappush(h, b_)
        S.add(f'[{a_},{b_}] starts at {a_}' + (f', but the earliest end is {h[0]}' if len(h) > 1 else '') + f': open a room. Rooms: {len(h)}.', intervals(ivs, {i: 'active'}, cursor=a_), st('heap of end times', sorted(h)), rooms=len(h))
S.add(f'Heap size = {len(h)} rooms.', intervals(ivs, {0: 'found', 1: 'found', 2: 'found'}), rooms=len(h))
save('meeting-rooms-ii', 'intervals = [[0,30],[5,10],[15,20]]', S, approach='Min-heap of end times')

# ---------------------------------------------------------------- Non-overlapping: sort by start, drop the longer end
ivs = sorted([(1, 2), (2, 3), (3, 4), (1, 3)]); S = Steps(); prev = ivs[0][1]; removed = 0; gone = []
S.add('Sort by start. When two overlap, remove one and keep whichever ends sooner (it leaves more room).', intervals(ivs, {0: 'good'}, cursor=prev), removed=0)
for i in range(1, len(ivs)):
    a_, b_ = ivs[i]
    if a_ >= prev:
        prev = b_
        S.add(f'[{a_},{b_}] starts at or after {a_ if False else "the kept end"}: no overlap, keep it. End = {prev}.', intervals(ivs, {**{g: 'muted' for g in gone}, i: 'good'}, cursor=prev), removed=removed)
    else:
        removed += 1; keep_end = min(prev, b_)
        gone.append(i if b_ >= prev else i - 1)
        S.add(f'[{a_},{b_}] overlaps (starts before {prev}). Remove the one ending later; keep end {keep_end}.', intervals(ivs, {**{g: 'muted' for g in gone}, i: 'bad'}, cursor=keep_end), removed=removed)
        prev = keep_end
S.add(f'Removed {removed}.', intervals(ivs, {g: 'muted' for g in gone}), removed=removed)
save('non-overlapping-intervals', 'intervals = [[1,2],[2,3],[3,4],[1,3]]', S, approach='Sort by start, drop the longer end')

# ---------------------------------------------------------------- Rotate Image: four cells at a time
M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]; n = 3; S = Steps()
S.add('One layer at a time. Each cell on the top edge starts a 4-cycle: top ← left ← bottom ← right ← top.', grid(M))
l, r = 0, n - 1
for i in range(r - l):
    cyc = [(l, l + i), (r - i, l), (r, r - i), (l + i, r)]
    top = M[l][l + i]
    M[l][l + i] = M[r - i][l]; M[r - i][l] = M[r][r - i]; M[r][r - i] = M[l + i][r]; M[l + i][r] = top
    S.add(f'Cycle {i + 1}: rotate the four cells ' + ', '.join(f'({a_},{b_})' for a_, b_ in cyc) + ' one quarter turn.', grid(M, {p: 'active' for p in cyc}))
S.add('The centre stays put. Rotated in place with one temporary variable.', grid(M, {(a_, b_): 'found' for a_ in range(n) for b_ in range(n)}))
save('rotate-image', 'matrix = [[1,2,3],[4,5,6],[7,8,9]]', S, approach='Rotate four cells at a time')

# ---------------------------------------------------------------- Reverse Bits: swap halves with masks (8-bit demo)
bits = lambda x: [int(ch) for ch in format(x & 0xFF, '08b')]
x = 0b00001101; S = Steps()
S.add('8-bit version of the same trick: swap the two halves, then swap pairs inside each half, then neighbouring bits.', arr(bits(x), label='n'))
x = ((x & 0xF0) >> 4) | ((x & 0x0F) << 4)
S.add('Swap the 4-bit halves: (n & 11110000) >> 4 | (n & 00001111) << 4.', arr(bits(x), marks={i: 'active' for i in range(8)}, label='n'))
x = ((x & 0xCC) >> 2) | ((x & 0x33) << 2)
S.add('Swap 2-bit pairs in each half: masks 11001100 and 00110011.', arr(bits(x), marks={i: 'window' for i in range(8)}, label='n'))
x = ((x & 0xAA) >> 1) | ((x & 0x55) << 1)
S.add('Swap neighbouring bits: masks 10101010 and 01010101.', arr(bits(x), marks={i: 'active' for i in range(8)}, label='n'))
S.add(f'Reversed: {format(x, "08b")}. 32 bits need one more round (16-bit halves): 5 steps, no loop.', arr(bits(x), marks={i: 'found' for i in range(8)}, label='n'))
save('reverse-bits', '8-bit example n = 00001101', S, approach='Swap halves with masks')
