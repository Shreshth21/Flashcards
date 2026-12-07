from vlib import Steps, arr, mp, st, grid, text, save

# ---------- Contains Duplicate: HashSet ----------
nums = [1, 2, 3, 1]
S = Steps(); seen = []
S.add('Walk the array, remembering every value in a set.', arr(nums), mp('seen (set)', []))
for i, x in enumerate(nums):
    if x in seen:
        S.add(f'{x} is already in the set, so it is a duplicate. Return true.', arr(nums, {'i': i}, marks={i: 'found', nums.index(x): 'found'}), mp('seen (set)', [(v, None) for v in seen], {x: 'found'}))
        break
    seen.append(x)
    S.add(f'{x} is new: add it to the set.', arr(nums, {'i': i}, marks={i: 'active'}), mp('seen (set)', [(v, None) for v in seen], {x: 'active'}))
save('contains-duplicate', 'nums = [1,2,3,1]', S)

# ---------- Valid Anagram: frequency counts ----------
s_, t_ = 'anagram', 'nagaram'
S = Steps(); count = {}
def cnt_panel(hl=()):
    return mp('count (s adds, t subtracts)', sorted(count.items()), {k: 'active' for k in hl})
S.add('Same length, so compare letter counts: +1 for each letter of s, −1 for each letter of t.', arr(list(s_), label='s'), arr(list(t_), label='t'), cnt_panel())
for i in range(len(s_)):
    count[s_[i]] = count.get(s_[i], 0) + 1
    count[t_[i]] = count.get(t_[i], 0) - 1
    S.add(f"i = {i}: count['{s_[i]}'] += 1, count['{t_[i]}'] -= 1.", arr(list(s_), {'i': i}, marks={i: 'active'}, label='s'), arr(list(t_), {'i': i}, marks={i: 'active'}, label='t'), cnt_panel({s_[i], t_[i]}))
S.add('Every count is back to 0, so t is an anagram of s. Return true.', arr(list(s_), label='s', marks={i: 'good' for i in range(7)}), arr(list(t_), label='t', marks={i: 'good' for i in range(7)}), mp('count', sorted(count.items()), {k: 'good' for k in count}))
save('valid-anagram', 's = "anagram", t = "nagaram"', S)

# ---------- Two Sum: one-pass map ----------
nums, target = [3, 2, 4, 7], 9
S = Steps(); need = {}
S.add('For each number, check if an earlier number needs it; otherwise record what this one needs (target − x).', arr(nums), mp('need → index', []), target=target)
for i, x in enumerate(nums):
    if x in need:
        S.add(f'{x} is in the map: index {need[x]} needed it. Answer [{need[x]}, {i}].', arr(nums, {'i': i}, marks={i: 'found', need[x]: 'found'}), mp('need → index', sorted(need.items()), {x: 'found'}), target=target)
        break
    need[target - x] = i
    S.add(f'{x} is not needed yet. Record that index {i} needs {target - x}.', arr(nums, {'i': i}, marks={i: 'active'}), mp('need → index', sorted(need.items()), {target - x: 'active'}), target=target)
save('two-sum', 'nums = [3,2,4,7], target = 9', S)

# ---------- Group Anagrams: count key ----------
strs = ['eat', 'tea', 'tan', 'ate', 'nat', 'bat']
S = Steps(); groups = {}
def key_of(w):
    c = {}
    for ch in w: c[ch] = c.get(ch, 0) + 1
    return ''.join(f'{k}{c[k]}' for k in sorted(c))
S.add('Give each word a key from its letter counts (shown compactly, e.g. a1e1t1). Anagrams share a key.', arr(strs), mp('key → words', []))
for i, w in enumerate(strs):
    k = key_of(w)
    new = k not in groups
    groups.setdefault(k, []).append(w)
    S.add(f'"{w}" has key {k}. ' + ('New key: start a group.' if new else 'Key exists: add it to that group.'), arr(strs, {'i': i}, marks={i: 'active'}), mp('key → words', [(kk, ', '.join(v)) for kk, v in groups.items()], {k: 'active'}))
S.add('Return the groups (the map values).', arr(strs, marks={i: 'done' for i in range(len(strs))}), mp('key → words', [(kk, ', '.join(v)) for kk, v in groups.items()], {kk: 'good' for kk in groups}))
save('group-anagrams', 'strs = ["eat","tea","tan","ate","nat","bat"]', S)

# ---------- Top K Frequent: bucket sort ----------
nums, k = [1, 1, 1, 2, 2, 3], 2
S = Steps(); count = {}
for x in nums: count[x] = count.get(x, 0) + 1
S.add('Count each number.', arr(nums), mp('count', sorted(count.items())), k=k)
buckets = [[] for _ in range(len(nums) + 1)]
for x, f in count.items(): buckets[f].append(x)
bl = [','.join(map(str, b)) if b else '·' for b in buckets]
S.add('bucket[f] holds the numbers seen f times. A frequency is at most n, so n + 1 buckets are enough.', arr(bl, label='bucket (index = frequency)'), mp('count', sorted(count.items())), k=k)
res = []
for f in range(len(nums), 0, -1):
    if buckets[f]:
        for x in buckets[f]:
            if len(res) < k: res.append(x)
        S.add(f'Bucket {f} has {buckets[f]}: take them. Result so far {res}.', arr(bl, {'f': f}, label='bucket (index = frequency)', marks={f: 'good'}), text('result', res), k=k)
        if len(res) == k: break
S.add(f'Collected k = {k} numbers from the highest buckets: {res}.', arr(bl, label='bucket (index = frequency)'), text('result', res), k=k)
save('top-k-frequent-elements', 'nums = [1,1,1,2,2,3], k = 2', S)

# ---------- Encode and Decode Strings ----------
strs = ['ab', 'c#d']
enc = ''.join(f'{len(s)}#{s}' for s in strs)
S = Steps()
S.add(f'Encode: write each string as length + "#" + string. Result: "{enc}".', text('strings', strs), arr(list(enc), label='encoded'))
i = 0; out = []
while i < len(enc):
    j = i
    while enc[j] != '#': j += 1
    ln = int(enc[i:j])
    S.add(f'Decode: read digits from i = {i} up to "#" at j = {j}: length {ln}.', arr(list(enc), {'i': i, 'j': j}, marks={**{x: 'compare' for x in range(i, j)}, j: 'active'}, label='encoded'), text('decoded', out))
    word = enc[j + 1:j + 1 + ln]
    out.append(word)
    S.add(f'Take exactly {ln} chars after "#": "{word}". The "#" inside it is just content.', arr(list(enc), {'i': i}, marks={x: 'good' for x in range(j + 1, j + 1 + ln)}, label='encoded'), text('decoded', out))
    i = j + 1 + ln
S.add('Done: both strings recovered exactly.', arr(list(enc), label='encoded'), text('decoded', out))
save('encode-and-decode-strings', 'strs = ["ab","c#d"]', S)

# ---------- Product of Array Except Self ----------
nums = [1, 2, 3, 4]
n = len(nums); res = [1] * n
S = Steps()
S.add('res starts as all 1s. Pass 1 writes the product of everything to the LEFT of each index.', arr(nums, label='nums'), arr(res, label='res'), prod=1)
prod = 1
for i in range(1, n):
    prod *= nums[i - 1]; res[i] *= prod
    S.add(f'prod *= nums[{i-1}] → {prod}; res[{i}] = {res[i]}.', arr(nums, {'i': i}, marks={i - 1: 'compare'}, label='nums'), arr(res, {'i': i}, marks={i: 'active'}, label='res'), prod=prod)
prod = 1
S.add('Pass 2 goes right to left, multiplying in the product of everything to the RIGHT.', arr(nums, label='nums'), arr(res, label='res'), prod=prod)
for i in range(n - 2, -1, -1):
    prod *= nums[i + 1]; res[i] *= prod
    S.add(f'prod *= nums[{i+1}] → {prod}; res[{i}] = {res[i]}.', arr(nums, {'i': i}, marks={i + 1: 'compare'}, label='nums'), arr(res, {'i': i}, marks={i: 'active'}, label='res'), prod=prod)
S.add(f'Each res[i] = left product × right product: {res}.', arr(nums, label='nums'), arr(res, marks={i: 'good' for i in range(n)}, label='res'))
save('product-of-array-except-self', 'nums = [1,2,3,4]', S)

# ---------- Valid Sudoku (small view: first rows, then a conflict) ----------
B = [list('53..7....'), list('6..195...'), list('.98....6.'), list('8...6...3'), list('4..8.3..1'), list('7...2...6'), list('.6....28.'), list('...419..5'), list('....8..79')]
B[2][2] = '5'  # creates a duplicate 5 in the top-left box
S = Steps()
rows = [set() for _ in range(9)]; cols = [set() for _ in range(9)]; boxes = [set() for _ in range(9)]
S.add('Scan cells row by row. Each digit must be new in its row set, column set and box set (box = (r/3)*3 + c/3).', grid([[c if c != '.' else '' for c in r] for r in B]))
cells = [(r, c) for r in range(9) for c in range(9) if B[r][c] != '.']
shown = 0
for r, c in cells:
    d = B[r][c]; b = (r // 3) * 3 + c // 3
    dup = d in rows[r] or d in cols[c] or d in boxes[b]
    g = [[x if x != '.' else '' for x in row] for row in B]
    if dup:
        where = 'row' if d in rows[r] else 'column' if d in cols[c] else 'box'
        other = [(rr, cc) for rr, cc in cells if B[rr][cc] == d and (rr, cc) != (r, c) and ((where == 'row' and rr == r) or (where == 'column' and cc == c) or (where == 'box' and (rr // 3) * 3 + cc // 3 == b))][0]
        S.add(f'Cell ({r},{c}) = {d}, but box {b} already has a {d}. Invalid: return false.', grid(g, {(r, c): 'bad', other: 'bad'}), mp(f'box {b}', [(x, None) for x in sorted(boxes[b])], {d: 'bad'}))
        break
    rows[r].add(d); cols[c].add(d); boxes[b].add(d)
    shown += 1
    if shown <= 6 or r == 2:
        S.add(f'Cell ({r},{c}) = {d}: new in row {r}, column {c} and box {b}. Add it to all three.', grid(g, {(r, c): 'active'}), mp(f'row {r}', [(x, None) for x in sorted(rows[r])], {d: 'active'}), mp(f'box {b}', [(x, None) for x in sorted(boxes[b])], {d: 'active'}))
save('valid-sudoku', 'A board with a repeated 5 in the top-left box', S)

# ---------- Longest Consecutive Sequence ----------
nums = [100, 4, 200, 1, 3, 2]
S = Steps(); st_ = set(nums); best = 0
order = list(dict.fromkeys(nums))
S.add('Put every number in a set. Only count from a number whose x − 1 is missing: the start of a run.', arr(nums), mp('set', [(x, None) for x in sorted(st_)]), best=best)
for x in order:
    i = nums.index(x)
    if x - 1 in st_:
        S.add(f'{x}: {x-1} exists, so {x} is not a start. Skip.', arr(nums, {'x': i}, marks={i: 'muted'}), mp('set', [(v, None) for v in sorted(st_)], {x - 1: 'compare'}), best=best)
        continue
    ln = 1
    while x + ln in st_: ln += 1
    best = max(best, ln)
    run = list(range(x, x + ln))
    S.add(f'{x} starts a run: {run} has length {ln}.', arr(nums, {'x': i}, marks={nums.index(v): 'good' for v in run}), mp('set', [(v, None) for v in sorted(st_)], {v: 'good' for v in run}), best=best)
S.add(f'Longest run = {best}.', arr(nums, marks={nums.index(v): 'found' for v in range(1, 5)}), text('answer', best))
save('longest-consecutive-sequence', 'nums = [100,4,200,1,3,2]', S)

# ---------- Valid Palindrome ----------
s = 'Step on no pets'
S = Steps(); l, r = 0, len(s) - 1
chars = [c if c != ' ' else '␣' for c in s]
S.add('l from the left, r from the right. Skip anything that is not a letter or digit; compare lowercase.', arr(chars, {'l': l, 'r': r}, indices=False))
while l < r:
    skipped = []
    while l < r and not s[l].isalnum(): skipped.append(l); l += 1
    while l < r and not s[r].isalnum(): skipped.append(r); r -= 1
    marks = {x: 'muted' for x in skipped}
    if s[l].lower() != s[r].lower():
        S.add(f'"{s[l]}" ≠ "{s[r]}": not a palindrome.', arr(chars, {'l': l, 'r': r}, marks={**marks, l: 'bad', r: 'bad'}, indices=False)); break
    S.add((f'Skipped spaces. ' if skipped else '') + f'"{s[l].lower()}" == "{s[r].lower()}": move both inward.', arr(chars, {'l': l, 'r': r}, marks={**marks, l: 'good', r: 'good'}, indices=False))
    l += 1; r -= 1
else:
    S.add('The pointers met without a mismatch: it is a palindrome.', arr(chars, marks={i: 'good' for i, c in enumerate(s) if c.isalnum()}, indices=False))
save('valid-palindrome', 's = "Step on no pets"', S)

# ---------- Two Sum II: two pointers ----------
nums, target = [2, 3, 4, 7, 11, 15], 9
S = Steps(); l, r = 0, len(nums) - 1
S.add('Sorted array: start at both ends.', arr(nums, {'l': l, 'r': r}), target=target)
while l < r:
    sm = nums[l] + nums[r]
    if sm == target:
        S.add(f'{nums[l]} + {nums[r]} = {sm}: found. Return [{l+1}, {r+1}] (1-indexed).', arr(nums, {'l': l, 'r': r}, marks={l: 'found', r: 'found'}), target=target, sum=sm); break
    if sm > target:
        S.add(f'{nums[l]} + {nums[r]} = {sm} > {target}: too big, so move r left.', arr(nums, {'l': l, 'r': r}, marks={l: 'compare', r: 'bad'}), target=target, sum=sm); r -= 1
    else:
        S.add(f'{nums[l]} + {nums[r]} = {sm} < {target}: too small, so move l right.', arr(nums, {'l': l, 'r': r}, marks={l: 'bad', r: 'compare'}), target=target, sum=sm); l += 1
save('two-sum-ii-input-array-is-sorted', 'numbers = [2,3,4,7,11,15], target = 9', S)

# ---------- 3Sum ----------
nums = sorted([-1, 0, 1, 2, -1, -4])
S = Steps(); res = []
S.add(f'Sort first: {nums}. Fix i, then two-pointer the rest for a sum of −nums[i].', arr(nums), text('triplets', res))
n = len(nums)
for i in range(n - 2):
    if i > 0 and nums[i] == nums[i - 1]:
        S.add(f'nums[{i}] = {nums[i]} equals the previous value: skip it to avoid duplicates.', arr(nums, {'i': i}, marks={i: 'muted'}), text('triplets', res)); continue
    lo, hi = i + 1, n - 1
    while lo < hi:
        sm = nums[i] + nums[lo] + nums[hi]
        if sm == 0:
            res.append([nums[i], nums[lo], nums[hi]])
            S.add(f'{nums[i]} + {nums[lo]} + {nums[hi]} = 0: record it, skip equal values, move both.', arr(nums, {'i': i, 'lo': lo, 'hi': hi}, marks={i: 'found', lo: 'found', hi: 'found'}), text('triplets', res))
            while lo < hi and nums[lo] == nums[lo + 1]: lo += 1
            while lo < hi and nums[hi] == nums[hi - 1]: hi -= 1
            lo += 1; hi -= 1
        elif sm > 0:
            S.add(f'Sum {sm} > 0: move hi left.', arr(nums, {'i': i, 'lo': lo, 'hi': hi}, marks={i: 'active', lo: 'compare', hi: 'bad'}), text('triplets', res)); hi -= 1
        else:
            S.add(f'Sum {sm} < 0: move lo right.', arr(nums, {'i': i, 'lo': lo, 'hi': hi}, marks={i: 'active', lo: 'bad', hi: 'compare'}), text('triplets', res)); lo += 1
S.add(f'Done: {res}.', arr(nums), text('triplets', res))
save('3sum', 'nums = [-1,0,1,2,-1,-4]', S)

# ---------- Container With Most Water (skip shorter lines) ----------
h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
S = Steps(); l, r, best = 0, len(h) - 1, 0
S.add('Start with the widest container. The shorter line is the bottleneck.', arr(h, {'l': l, 'r': r}, bars=True), best=best)
while l < r:
    m = min(h[l], h[r]); area = m * (r - l); best = max(best, area)
    S.add(f'min({h[l]}, {h[r]}) × {r - l} = {area}. Best = {best}. Now skip every line ≤ {m} on both sides.', arr(h, {'l': l, 'r': r}, rng=(l, r), bars=True, fill=[m if l <= i <= r else 0 for i in range(len(h))], marks={l: 'active', r: 'active'}), area=area, best=best)
    while l < r and h[l] <= m: l += 1
    while l < r and h[r] <= m: r -= 1
S.add(f'Pointers met. Maximum area = {best}.', arr(h, bars=True), text('answer', best))
save('container-with-most-water', 'height = [1,8,6,2,5,4,8,3,7]', S)

# ---------- Trapping Rain Water (two pointers) ----------
h = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
n = len(h); lmax, rmax, l, r, res = h[0], h[n - 1], 1, n - 2, 0
level = list(h)
S = Steps()
S.add('Water above a bar = min(tallest left, tallest right) − its height. The side with the smaller max is already decided.', arr(h, {'l': l, 'r': r}, bars=True), lmax=lmax, rmax=rmax, water=res)
while l <= r:
    if lmax <= rmax:
        cmp = f'lmax ({lmax}) ≤ rmax ({rmax})'
        lmax = max(lmax, h[l]); add = lmax - h[l]; res += add; level[l] = lmax
        S.add(f'{cmp}, so the left side is decided. lmax = {lmax}; bar {l} holds {lmax} − {h[l]} = {add}. Move l.', arr(h, {'l': l, 'r': r}, bars=True, fill=level, marks={l: 'active'}), lmax=lmax, rmax=rmax, water=res); l += 1
    else:
        cmp = f'rmax ({rmax}) < lmax ({lmax})'
        rmax = max(rmax, h[r]); add = rmax - h[r]; res += add; level[r] = rmax
        S.add(f'{cmp}, so the right side is decided. rmax = {rmax}; bar {r} holds {rmax} − {h[r]} = {add}. Move r.', arr(h, {'l': l, 'r': r}, bars=True, fill=level, marks={r: 'active'}), lmax=lmax, rmax=rmax, water=res); r -= 1
S.add(f'Total trapped water = {res}.', arr(h, bars=True, fill=level), text('answer', res))
save('trapping-rain-water', 'height = [0,1,0,2,1,0,1,3,2,1,2,1]', S)
