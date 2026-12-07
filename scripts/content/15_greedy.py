import os, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, save

S_ = 'added'

# ---------------------------------------------------------------- Maximum Subarray
P('maximum-subarray', ['greedy', 'dynamic-programming', 'divide-and-conquer'],
  """Given an integer array, return the largest sum of a contiguous non-empty subarray.""",
  [('nums = [-2,1,-3,4,-1,2,1,-5,4]', '6 ([4,-1,2,1])'), ('nums = [1]', '1'), ('nums = [5,4,-1,7,8]', '23')],
  ['1 ≤ nums.length ≤ 10⁵', '−10⁴ ≤ nums[i] ≤ 10⁴'],
  ["Kadane's algorithm"], 'A running sum that has gone negative can only hurt whatever comes next, so drop it and start fresh at the current element.',
  [
    A('Every subarray', 'For each start, extend to the right keeping a running sum.', 'O(n²)', 'O(1)', '''
      for i: sum = 0
        for j from i: sum += nums[j]; best = max(best, sum)''', '''
      public int maxSubArray(int[] nums) {
          int best = Integer.MIN_VALUE;
          for (int i = 0; i < nums.length; i++) {
              int sum = 0;
              for (int j = i; j < nums.length; j++) {
                  sum += nums[j];
                  best = Math.max(best, sum);
              }
          }
          return best;
      }''', source=S_),
    A('Divide and conquer', 'Best subarray is in the left half, the right half, or crosses the middle (best suffix of left + best prefix of right).', 'O(n log n)', 'O(log n)', '''
      solve(l, r): if l == r: return nums[l]
        m = (l + r) / 2
        cross = best suffix sum of [l..m] + best prefix sum of [m+1..r]
        return max(solve(l, m), solve(m+1, r), cross)''', '''
      public int maxSubArray(int[] nums) {
          return solve(nums, 0, nums.length - 1);
      }

      private int solve(int[] a, int l, int r) {
          if (l == r) return a[l];
          int m = (l + r) / 2;
          int leftBest = Integer.MIN_VALUE, sum = 0;
          for (int i = m; i >= l; i--) {
              sum += a[i];
              leftBest = Math.max(leftBest, sum);
          }
          int rightBest = Integer.MIN_VALUE;
          sum = 0;
          for (int i = m + 1; i <= r; i++) {
              sum += a[i];
              rightBest = Math.max(rightBest, sum);
          }
          return Math.max(Math.max(solve(a, l, m), solve(a, m + 1, r)), leftBest + rightBest);
      }''', source=S_),
    A("Kadane's algorithm", 'cur = max(x, cur + x): extend the current run or restart at x. Track the best cur.', 'O(n)', 'O(1)', '''
      cur = best = nums[0]
      for x in nums[1..]: cur = max(x, cur + x); best = max(best, cur)
      return best''', '''
      public int maxSubArray(int[] nums) {
          int cur = nums[0], best = nums[0];
          for (int i = 1; i < nums.length; i++) {
              cur = Math.max(nums[i], cur + nums[i]);
              best = Math.max(best, cur);
          }
          return best;
      }''', source=S_, optimal=True),
  ],
  ['All negative numbers: the answer is the largest single element, so do not start best at 0.'])
T('maximum-subarray', [('new C().maxSubArray(a(-2,1,-3,4,-1,2,1,-5,4))', '6'), ('new C().maxSubArray(a(1))', '1'), ('new C().maxSubArray(a(5,4,-1,7,8))', '23'), ('new C().maxSubArray(a(-3,-1,-2))', '-1')])

nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]; S = Steps(); cur = best = nums[0]; start = bs = be = 0
S.add('cur = best sum of a subarray ending here. If cur goes negative, the next element is better off alone.', arr(nums, {'i': 0}, marks={0: 'active'}), cur=cur, best=best)
for i in range(1, len(nums)):
    x = nums[i]
    if cur + x < x: cur = x; start = i; msg = f'{x} alone beats {cur - x + x if False else "continuing"}: restart here.'
    else: cur += x; msg = f'Extend: cur = {cur}.'
    if cur > best: best, bs, be = cur, start, i
    S.add(f'x = {x}. ' + (f'Restart at {x} (old run was negative).' if start == i else f'Extend the run: cur = {cur}.'), arr(nums, {'i': i}, rng=(start, i), marks={i: 'active'}), cur=cur, best=best)
S.add(f'Best = {best}: [4,-1,2,1].', arr(nums, rng=(bs, be), marks={j: 'found' for j in range(bs, be + 1)}), best=best)
save('maximum-subarray', 'nums = [-2,1,-3,4,-1,2,1,-5,4]', S)

# ---------------------------------------------------------------- Jump Game
P('jump-game', ['greedy', 'dynamic-programming'],
  """nums[i] is the maximum jump length from index i. Starting at index 0, return true if you can reach the last index.""",
  [('nums = [2,3,1,1,4]', 'true'), ('nums = [3,2,1,0,4]', 'false')],
  ['1 ≤ nums.length ≤ 10⁴', '0 ≤ nums[i] ≤ 10⁵'],
  ['Greedy (shift the goal)'], 'Walk backwards keeping a "goal" index. If i can jump to the goal (i + nums[i] ≥ goal), i becomes the new goal. Success if the goal reaches 0.',
  [
    A('DP over indices', 'good[i] = some j in (i, i + nums[i]] is good. Fill from the end.', 'O(n²)', 'O(n)', '''
      good[n-1] = true
      for i from n-2 down to 0:
        good[i] = any good[j] for j in i+1..min(n-1, i+nums[i])
      return good[0]''', '''
      public boolean canJump(int[] nums) {
          int n = nums.length;
          boolean[] good = new boolean[n];
          good[n - 1] = true;
          for (int i = n - 2; i >= 0; i--)
              for (int j = i + 1; j <= Math.min(n - 1, i + nums[i]); j++)
                  if (good[j]) {
                      good[i] = true;
                      break;
                  }
          return good[0];
      }''', source=S_),
    A('Greedy max reach', 'Scan left to right tracking the furthest index reachable. If i ever exceeds it, you are stuck.', 'O(n)', 'O(1)', '''
      reach = 0
      for i in 0..n-1:
        if i > reach: return false
        reach = max(reach, i + nums[i])
      return true''', '''
      public boolean canJump(int[] nums) {
          int reach = 0;
          for (int i = 0; i < nums.length; i++) {
              if (i > reach) return false;
              reach = Math.max(reach, i + nums[i]);
          }
          return true;
      }''', source=S_),
    A('Greedy goal shifting', 'goal = last index; for i from the end, if i + nums[i] ≥ goal, set goal = i. Return goal == 0.', 'O(n)', 'O(1)', '''
      goal = n - 1
      for i from n-2 down to 0: if i + nums[i] >= goal: goal = i
      return goal == 0''', '''
      public boolean canJump(int[] nums) {
          int goal = nums.length - 1;
          for (int i = nums.length - 2; i >= 0; i--)
              if (i + nums[i] >= goal) goal = i;
          return goal == 0;
      }''', source=S_, optimal=True),
  ],
  ['A 0 is only a problem if you cannot jump over it.'])
T('jump-game', [('new C().canJump(a(2,3,1,1,4))', 'true'), ('new C().canJump(a(3,2,1,0,4))', 'false'), ('new C().canJump(a(0))', 'true'), ('new C().canJump(a(2,0,0))', 'true')])

nums = [3, 2, 1, 0, 4]; S = Steps(); goal = 4
S.add('Goal starts at the last index. Walk backwards: any index that can reach the goal becomes the new goal.', arr(nums, {'goal': goal}, marks={goal: 'found'}))
for i in range(3, -1, -1):
    if i + nums[i] >= goal:
        goal = i; S.add(f'i = {i}: {i} + {nums[i]} ≥ goal → goal = {i}.', arr(nums, {'i': i, 'goal': goal}, marks={i: 'good'}))
    else:
        S.add(f'i = {i}: {i} + {nums[i]} = {i + nums[i]} < goal {goal}. Cannot reach it.', arr(nums, {'i': i, 'goal': goal}, marks={i: 'bad', goal: 'found'}))
S.add('Goal never reached index 0 (everything stops at the 0): false.', arr(nums, {'goal': goal}, marks={3: 'bad'}), answer='false')
save('jump-game', 'nums = [3,2,1,0,4]', S)

# ---------------------------------------------------------------- Jump Game II
P('jump-game-ii', ['greedy', 'bfs', 'dynamic-programming'],
  """nums[i] is the maximum jump from index i. Return the minimum number of jumps to reach the last index (it is always reachable).""",
  [('nums = [2,3,1,1,4]', '2 (0 → 1 → 4)'), ('nums = [2,3,0,1,4]', '2')],
  ['1 ≤ nums.length ≤ 10⁴'],
  ['Greedy BFS by ranges'], 'Think of BFS levels: the indices reachable with k jumps form a contiguous range. The next range ends at the furthest jump from anywhere in the current range.',
  [
    A('DP', 'dp[i] = fewest jumps to reach i. For each i, relax every index it can reach.', 'O(n²)', 'O(n)', '''
      dp = [∞]; dp[0] = 0
      for i: for j in i+1..i+nums[i]: dp[j] = min(dp[j], dp[i] + 1)
      return dp[n-1]''', '''
      public int jump(int[] nums) {
          int n = nums.length;
          int[] dp = new int[n];
          Arrays.fill(dp, Integer.MAX_VALUE);
          dp[0] = 0;
          for (int i = 0; i < n; i++)
              for (int j = i + 1; j <= Math.min(n - 1, i + nums[i]); j++)
                  dp[j] = Math.min(dp[j], dp[i] + 1);
          return dp[n - 1];
      }''', source=S_),
    A('Greedy ranges (implicit BFS)', 'Keep the current range [l, r]. The next range is [r + 1, furthest]. Count ranges until r reaches the end.', 'O(n)', 'O(1)', '''
      jumps = 0; l = r = 0
      while r < n - 1:
        far = max(i + nums[i] for i in l..r)
        l = r + 1; r = far; jumps += 1
      return jumps''', '''
      public int jump(int[] nums) {
          int jumps = 0, l = 0, r = 0;
          while (r < nums.length - 1) {
              int far = 0;
              for (int i = l; i <= r; i++) far = Math.max(far, i + nums[i]);
              l = r + 1;
              r = far;
              jumps++;
          }
          return jumps;
      }''', source=S_, optimal=True),
  ],
  ['Stop when the range covers the last index; do not jump from it.'])
T('jump-game-ii', [('new C().jump(a(2,3,1,1,4))', '2'), ('new C().jump(a(2,3,0,1,4))', '2'), ('new C().jump(a(0))', '0'), ('new C().jump(a(1,1,1,1))', '3')])

nums = [2, 3, 1, 1, 4]; S = Steps(); l = r = 0; jumps = 0
S.add('Range of indices reachable with 0 jumps: [0, 0].', arr(nums, rng=(0, 0)), jumps=0)
while r < len(nums) - 1:
    far = max(i + nums[i] for i in range(l, r + 1))
    l, r = r + 1, far; jumps += 1
    S.add(f'Jump {jumps}: from anywhere in the last range, the furthest reach is {far}. New range [{l}, {min(r, 4)}].', arr(nums, rng=(l, min(r, 4)), marks={j: 'active' for j in range(l, min(r, 4) + 1)}), jumps=jumps)
S.add(f'The range covers the last index: {jumps} jumps.', arr(nums, marks={0: 'found', 1: 'found', 4: 'found'}), jumps=jumps)
save('jump-game-ii', 'nums = [2,3,1,1,4]', S)

# ---------------------------------------------------------------- Gas Station
P('gas-station', ['greedy'],
  """Stations on a circular route have gas[i] fuel; driving from station i to i + 1 costs cost[i]. Starting with an empty tank, return the station index from which you can drive all the way round once, or −1. The answer is unique if it exists.""",
  [('gas = [1,2,3,4,5], cost = [3,4,5,1,2]', '3'), ('gas = [2,3,4], cost = [3,4,3]', '-1')],
  ['1 ≤ n ≤ 10⁵'],
  ['Greedy reset'], 'If total gas < total cost, impossible. Otherwise, run a tank from start; whenever it goes negative at i, no station between start and i can work, so restart at i + 1.',
  [
    A('Try every start', 'Simulate the full loop from each station.', 'O(n²)', 'O(1)', '''
      for s in 0..n-1:
        tank = 0; ok = true
        for k in 0..n-1: i = (s + k) % n; tank += gas[i] - cost[i]; if tank < 0: ok = false; break
        if ok: return s
      return -1''', '''
      public int canCompleteCircuit(int[] gas, int[] cost) {
          int n = gas.length;
          for (int s = 0; s < n; s++) {
              int tank = 0, k = 0;
              for (; k < n; k++) {
                  int i = (s + k) % n;
                  tank += gas[i] - cost[i];
                  if (tank < 0) break;
              }
              if (k == n) return s;
          }
          return -1;
      }''', source=S_),
    A('One pass', 'Check total ≥ 0. Scan once with a tank; when it drops below 0 at i, set start = i + 1 and empty the tank.', 'O(n)', 'O(1)', '''
      if sum(gas) < sum(cost): return -1
      tank = 0; start = 0
      for i: tank += gas[i] - cost[i]
             if tank < 0: tank = 0; start = i + 1
      return start''', '''
      public int canCompleteCircuit(int[] gas, int[] cost) {
          int total = 0, tank = 0, start = 0;
          for (int i = 0; i < gas.length; i++) {
              int diff = gas[i] - cost[i];
              total += diff;
              tank += diff;
              if (tank < 0) {
                  tank = 0;
                  start = i + 1;
              }
          }
          return total < 0 ? -1 : start;
      }''', source=S_, optimal=True),
  ],
  ['Why skip all of start..i? Each of them started with a non-negative tank from the earlier stations, and still failed by i, so starting there with less fuel fails too.'])
T('gas-station', [('new C().canCompleteCircuit(a(1,2,3,4,5),a(3,4,5,1,2))', '3'), ('new C().canCompleteCircuit(a(2,3,4),a(3,4,3))', '-1'), ('new C().canCompleteCircuit(a(5),a(4))', '0'), ('new C().canCompleteCircuit(a(5,1,2,3,4),a(4,4,1,5,1))', '4')])

gas = [1, 2, 3, 4, 5]; cost = [3, 4, 5, 1, 2]; diff = [g - c for g, c in zip(gas, cost)]; S = Steps(); tank = 0; start = 0
S.add(f'gas − cost per station. Total = {sum(diff)} ≥ 0, so some start works.', arr(diff, label='gas − cost'), tank=0, start=0)
for i, d in enumerate(diff):
    tank += d
    if tank < 0:
        S.add(f'Station {i}: tank = {tank} < 0. None of {start}..{i} can be the start: restart at {i + 1}.', arr(diff, {'i': i}, rng=(start, i), marks={i: 'bad'}, label='gas − cost'), tank=tank, start=i + 1)
        tank = 0; start = i + 1
    else:
        S.add(f'Station {i}: tank = {tank}.', arr(diff, {'i': i}, rng=(start, i), marks={i: 'good'}, label='gas − cost'), tank=tank, start=start)
S.add(f'Answer: start at station {start}.', arr(diff, marks={start: 'found'}, label='gas − cost'), start=start)
save('gas-station', 'gas = [1,2,3,4,5], cost = [3,4,5,1,2]', S)

# ---------------------------------------------------------------- Hand of Straights
P('hand-of-straights', ['greedy', 'hash-table', 'sorting'],
  """Can the cards in hand be split into groups of size groupSize, where each group is groupSize consecutive values?""",
  [('hand = [1,2,3,6,2,3,4,7,8], groupSize = 3', 'true ([1,2,3],[2,3,4],[6,7,8])'), ('hand = [1,2,3,4,5], groupSize = 4', 'false')],
  ['1 ≤ hand.length ≤ 10⁴', '1 ≤ groupSize ≤ hand.length'],
  ['Greedy from the smallest card'], 'The smallest remaining card must START a group (nothing smaller is left to precede it). So repeatedly take the smallest and consume the next groupSize − 1 values.',
  [
    A('Sort and remove from a list', 'Sort; repeatedly take the first card and remove x + 1, …, x + k − 1 from the list (linear search each).', 'O(n²)', 'O(n)', '''
      sort; list = hand
      while list: x = list[0]
        for v in x..x+k-1: if v not in list: return false; remove one v''', '''
      public boolean isNStraightHand(int[] hand, int groupSize) {
          if (hand.length % groupSize != 0) return false;
          List<Integer> cards = new ArrayList<>();
          for (int x : hand) cards.add(x);
          Collections.sort(cards);
          while (!cards.isEmpty()) {
              int x = cards.get(0);
              for (int v = x; v < x + groupSize; v++)
                  if (!cards.remove(Integer.valueOf(v))) return false;
          }
          return true;
      }''', source=S_),
    A('TreeMap of counts', 'Count each value in a sorted map. Take the smallest key x with count c > 0; the values x..x+k−1 must each have count ≥ c; subtract c from all of them.', 'O(n log n)', 'O(n)', '''
      count = sorted map of value -> count
      for x in keys ascending with count[x] = c > 0:
        for v in x..x+k-1:
          if count[v] < c: return false
          count[v] -= c
      return true''', '''
      public boolean isNStraightHand(int[] hand, int groupSize) {
          if (hand.length % groupSize != 0) return false;
          TreeMap<Integer, Integer> count = new TreeMap<>();
          for (int x : hand) count.merge(x, 1, Integer::sum);
          for (int x : count.keySet()) {
              int c = count.get(x);
              if (c == 0) continue;
              for (int v = x; v < x + groupSize; v++) {
                  int have = count.getOrDefault(v, 0);
                  if (have < c) return false;
                  count.put(v, have - c);
              }
          }
          return true;
      }''', source=S_, optimal=True),
  ],
  ['Check hand.length % groupSize first.', 'Starting groups from any card other than the smallest can strand cards.'])
T('hand-of-straights', [('new C().isNStraightHand(a(1,2,3,6,2,3,4,7,8),3)', 'true'), ('new C().isNStraightHand(a(1,2,3,4,5),4)', 'false'), ('new C().isNStraightHand(a(1,1,2,2,3,3),3)', 'true'), ('new C().isNStraightHand(a(8,10,12),3)', 'false')])

hand = [1, 2, 3, 6, 2, 3, 4, 7, 8]; cnt = dict(sorted(Counter(hand).items())); S = Steps()
S.add('Count each card. The smallest remaining card must start a group.', mp('count', [(str(k), str(v)) for k, v in cnt.items()]))
for x in list(cnt):
    c = cnt[x]
    if c == 0: continue
    for v in range(x, x + 3): cnt[v] -= c
    S.add(f'Smallest left is {x} (×{c}): use {c} group(s) {list(range(x, x + 3))}.', mp('count', [(str(k), str(v)) for k, v in cnt.items()], marks={str(v): 'active' for v in range(x, x + 3)}))
S.add('Every count reached 0: true.', mp('count', [(str(k), str(v)) for k, v in cnt.items()], marks={str(k): 'done' for k in cnt}), answer='true')
save('hand-of-straights', 'hand = [1,2,3,6,2,3,4,7,8], groupSize = 3', S)

# ---------------------------------------------------------------- Merge Triplets to Form Target Triplet
P('merge-triplets-to-form-target-triplet', ['greedy'],
  """You may repeatedly merge two triplets into their element-wise maximum. Return true if the target triplet [x, y, z] can be obtained (as one of the triplets).""",
  [('triplets = [[2,5,3],[1,8,4],[1,7,5]], target = [2,7,5]', 'true'), ('triplets = [[3,4,5],[4,5,6]], target = [3,2,5]', 'false')],
  ['1 ≤ triplets.length ≤ 10⁵', 'Values 1..1000'],
  ['Greedy filter'], 'Any triplet with a value above the target in some position can never be used (max only grows). Merge all the others; succeed if together they hit every target value.',
  [
    A('Filter and merge', 'Skip triplets that exceed the target anywhere. For the rest, record which positions equal the target. True if all three positions are covered.', 'O(n)', 'O(1)', '''
      good = {}
      for t in triplets:
        if t[0] > x or t[1] > y or t[2] > z: continue
        for k in 0..2: if t[k] == target[k]: good.add(k)
      return len(good) == 3''', '''
      public boolean mergeTriplets(int[][] triplets, int[] target) {
          boolean[] good = new boolean[3];
          for (int[] t : triplets) {
              if (t[0] > target[0] || t[1] > target[1] || t[2] > target[2]) continue;
              for (int k = 0; k < 3; k++) if (t[k] == target[k]) good[k] = true;
          }
          return good[0] && good[1] && good[2];
      }''', source=S_, optimal=True),
  ],
  ['Merging is only ever helpful with "safe" triplets; one unsafe value ruins the result permanently.'])
T('merge-triplets-to-form-target-triplet', [('new C().mergeTriplets(new int[][]{{2,5,3},{1,8,4},{1,7,5}},a(2,7,5))', 'true'), ('new C().mergeTriplets(new int[][]{{3,4,5},{4,5,6}},a(3,2,5))', 'false'), ('new C().mergeTriplets(new int[][]{{2,5,3},{2,3,4},{1,2,5},{5,2,3}},a(5,5,5))', 'true')])

trip = [[2, 5, 3], [1, 8, 4], [1, 7, 5]]; target = [2, 7, 5]; S = Steps(); good = set()
S.add('Target [2,7,5]. A triplet with any value above the target can never be merged in.', text('triplets', trip), arr(target, label='target'))
for t in trip:
    if any(t[k] > target[k] for k in range(3)):
        S.add(f'{t}: {t[1]} > 7, unusable. Skip.', arr(t, marks={k: 'bad' for k in range(3) if t[k] > target[k]}, label='triplet'), arr(target, marks={k: 'good' for k in good}, label='target'))
        continue
    for k in range(3):
        if t[k] == target[k]: good.add(k)
    S.add(f'{t} is safe; it provides positions {sorted(k for k in range(3) if t[k] == target[k])}.', arr(t, marks={k: 'good' for k in range(3) if t[k] == target[k]}, label='triplet'), arr(target, marks={k: 'good' for k in good}, label='target'))
S.add('All three target values covered by safe triplets: true.', arr(target, marks={0: 'found', 1: 'found', 2: 'found'}, label='target'))
save('merge-triplets-to-form-target-triplet', 'target = [2,7,5]', S)

# ---------------------------------------------------------------- Partition Labels
P('partition-labels', ['greedy', 'hash-table', 'two-pointers', 'string'],
  """Split string s into as many parts as possible so that each letter appears in at most one part. Return the sizes of the parts in order.""",
  [('s = "ababcbacadefegdehijhklij"', '[9,7,8]'), ('s = "eccbbbbdec"', '[10]')],
  ['1 ≤ s.length ≤ 500', 'Lowercase letters'],
  ['Greedy with last occurrence'], 'Record each letter\'s last index. Walk the string extending the current part\'s end to the last index of every letter seen; when i reaches that end, close the part.',
  [
    A('Merge letter intervals', 'Each letter spans [first, last]. Sort these intervals by start and merge overlaps; each merged block is a part.', 'O(n)', 'O(1) (26 letters)', '''
      for each letter: interval [first, last]
      sort by start; merge overlapping intervals
      return lengths of merged intervals''', '''
      public List<Integer> partitionLabels(String s) {
          int[] first = new int[26], last = new int[26];
          Arrays.fill(first, -1);
          for (int i = 0; i < s.length(); i++) {
              int c = s.charAt(i) - 'a';
              if (first[c] == -1) first[c] = i;
              last[c] = i;
          }
          List<int[]> spans = new ArrayList<>();
          for (int c = 0; c < 26; c++) if (first[c] != -1) spans.add(new int[]{first[c], last[c]});
          spans.sort((a, b) -> a[0] - b[0]);
          List<Integer> res = new ArrayList<>();
          int start = spans.get(0)[0], end = spans.get(0)[1];
          for (int[] sp : spans) {
              if (sp[0] > end) {
                  res.add(end - start + 1);
                  start = sp[0];
              }
              end = Math.max(end, sp[1]);
          }
          res.add(end - start + 1);
          return res;
      }''', source=S_),
    A('Last index + one pass', 'last[c] = final index of c. Scan with end = max(end, last[s[i]]); when i == end, the part [start, end] is complete.', 'O(n)', 'O(1)', '''
      last[c] for each letter
      start = end = 0
      for i: end = max(end, last[s[i]])
             if i == end: res.add(end - start + 1); start = i + 1''', '''
      public List<Integer> partitionLabels(String s) {
          int[] last = new int[26];
          for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
          List<Integer> res = new ArrayList<>();
          int start = 0, end = 0;
          for (int i = 0; i < s.length(); i++) {
              end = Math.max(end, last[s.charAt(i) - 'a']);
              if (i == end) {
                  res.add(end - start + 1);
                  start = i + 1;
              }
          }
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Close a part exactly when i equals the furthest last-index seen so far.'])
T('partition-labels', [('new C().partitionLabels("ababcbacadefegdehijhklij")', '[9,7,8]'), ('new C().partitionLabels("eccbbbbdec")', '[10]'), ('new C().partitionLabels("abc")', '[1,1,1]')])

s = 'ababcbacadefegdehijhklij'; last = {c: i for i, c in enumerate(s)}; S = Steps(); start = end = 0; res = []
S.add('Precompute each letter\'s last index. Grow the current part until i reaches the furthest last index seen.', arr(list(s), indices=False), text('parts', res))
for i, c in enumerate(s):
    ext = last[c] > end
    end = max(end, last[c])
    if i == end:
        res.append(end - start + 1)
        S.add(f'i = {i} reaches the end of the part: close [{start}, {end}] (size {end - start + 1}).', arr(list(s), {'i': i}, rng=(start, end), marks={j: 'found' for j in range(start, end + 1)}, indices=False), text('parts', res))
        start = i + 1
    elif ext:
        S.add(f'"{c}" last appears at {last[c]}: the part must stretch to {end}.', arr(list(s), {'i': i, 'end': end}, rng=(start, end), marks={i: 'active'}, indices=False), text('parts', res))
S.add(f'Parts: {res}.', arr(list(s), indices=False), text('parts', res))
save('partition-labels', 's = "ababcbacadefegdehijhklij"', S)

# ---------------------------------------------------------------- Valid Parenthesis String
P('valid-parenthesis-string', ['greedy', 'stack', 'dynamic-programming', 'string'],
  """s contains '(', ')' and '*'. A '*' can be '(', ')' or empty. Return true if some choice makes s a valid parentheses string.""",
  [('s = "()"', 'true'), ('s = "(*)"', 'true'), ('s = "(*))"', 'true')],
  ['1 ≤ s.length ≤ 100'],
  ['Greedy range of open counts'], 'Track the possible number of unmatched "(" as a range [lo, hi]. "(" raises both; ")" lowers both; "*" lowers lo and raises hi. Fail if hi < 0; clamp lo at 0. Valid if lo == 0 at the end.',
  [
    A('Try every choice', 'Recurse on each "*" as "(", ")" or empty, tracking the open count.', 'O(3ⁿ)', 'O(n)', '''
      f(i, open): if open < 0: return false
        if i == n: return open == 0
        if s[i] == '(': return f(i+1, open+1)
        if s[i] == ')': return f(i+1, open-1)
        return f(i+1, open+1) or f(i+1, open-1) or f(i+1, open)''', '''
      public boolean checkValidString(String s) {
          return f(s, 0, 0);
      }

      private boolean f(String s, int i, int open) {
          if (open < 0) return false;
          if (i == s.length()) return open == 0;
          char c = s.charAt(i);
          if (c == '(') return f(s, i + 1, open + 1);
          if (c == ')') return f(s, i + 1, open - 1);
          return f(s, i + 1, open + 1) || f(s, i + 1, open - 1) || f(s, i + 1, open);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, open): at most n² states.', 'O(n²)', 'O(n²)', '''
      same recursion with memo[i][open]''', '''
      private Boolean[][] memo;

      public boolean checkValidString(String s) {
          memo = new Boolean[s.length() + 1][s.length() + 1];
          return f(s, 0, 0);
      }

      private boolean f(String s, int i, int open) {
          if (open < 0 || open > s.length() - i) return false;
          if (i == s.length()) return open == 0;
          if (memo[i][open] != null) return memo[i][open];
          char c = s.charAt(i);
          boolean ok;
          if (c == '(') ok = f(s, i + 1, open + 1);
          else if (c == ')') ok = f(s, i + 1, open - 1);
          else ok = f(s, i + 1, open + 1) || f(s, i + 1, open - 1) || f(s, i + 1, open);
          return memo[i][open] = ok;
      }''', source=S_),
    A('Two stacks of indices', 'Push indices of "(" and "*". A ")" pops an "(" if possible, else a "*". At the end, match each remaining "(" with a "*" that comes AFTER it.', 'O(n)', 'O(n)', '''
      for i, c in s:
        '(' → open.push(i); '*' → star.push(i)
        ')' → pop open, else pop star, else return false
      while open: if star empty or star.top < open.top: return false; pop both
      return true''', '''
      public boolean checkValidString(String s) {
          Deque<Integer> open = new ArrayDeque<>(), star = new ArrayDeque<>();
          for (int i = 0; i < s.length(); i++) {
              char c = s.charAt(i);
              if (c == '(') open.push(i);
              else if (c == '*') star.push(i);
              else if (!open.isEmpty()) open.pop();
              else if (!star.isEmpty()) star.pop();
              else return false;
          }
          while (!open.isEmpty()) {
              if (star.isEmpty() || star.peek() < open.peek()) return false;
              open.pop();
              star.pop();
          }
          return true;
      }''', source=S_),
    A('Greedy lo / hi', 'lo and hi bound the possible open count. Update per character; return false if hi < 0; clamp lo ≥ 0; answer lo == 0.', 'O(n)', 'O(1)', '''
      lo = hi = 0
      for c in s:
        '(' → lo++, hi++;  ')' → lo--, hi--;  '*' → lo--, hi++
        if hi < 0: return false
        lo = max(lo, 0)
      return lo == 0''', '''
      public boolean checkValidString(String s) {
          int lo = 0, hi = 0;
          for (char c : s.toCharArray()) {
              if (c == '(') {
                  lo++;
                  hi++;
              } else if (c == ')') {
                  lo--;
                  hi--;
              } else {
                  lo--;
                  hi++;
              }
              if (hi < 0) return false;
              lo = Math.max(lo, 0);
          }
          return lo == 0;
      }''', source=S_, optimal=True),
  ],
  ['hi < 0 means too many ")" even if every "*" were "(": fail immediately.', 'Clamping lo at 0 means "never let a star close something that is not open".'])
T('valid-parenthesis-string', [('new C().checkValidString("()")', 'true'), ('new C().checkValidString("(*)")', 'true'), ('new C().checkValidString("(*))")', 'true'), ('new C().checkValidString("*(")', 'false'), ('new C().checkValidString("(((**")', 'false'), ('new C().checkValidString(")")', 'false')])

s = '(*))'; S = Steps(); lo = hi = 0
S.add('[lo, hi] = the range of possible unmatched "(" counts.', arr(list(s)), lo=0, hi=0)
for i, c in enumerate(s):
    if c == '(': lo += 1; hi += 1
    elif c == ')': lo -= 1; hi -= 1
    else: lo -= 1; hi += 1
    clamp = lo < 0; lo = max(lo, 0)
    S.add(f'"{c}": ' + {'(': 'both go up.', ')': 'both go down.', '*': 'could be ")" (lo − 1) or "(" (hi + 1).'}[c] + (' Clamp lo to 0.' if clamp else '') + f' Range [{lo}, {hi}].', arr(list(s), {'i': i}, marks={i: 'active'}), lo=lo, hi=hi)
S.add('lo = 0 at the end: the "*" can act as "(" and everything matches.', arr(list(s), marks={j: 'found' for j in range(4)}), lo=lo, hi=hi)
save('valid-parenthesis-string', 's = "(*))"', S)
