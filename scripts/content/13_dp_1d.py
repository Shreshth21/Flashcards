import os, sys, bisect
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, save

S_ = 'added'

def dp_row(dp, i=None, marks=None, label='dp'):
    shown = ['·' if v is None else v for v in dp]
    m = {j: 'done' for j, v in enumerate(dp) if v is not None}
    if i is not None: m[i] = 'active'
    if marks: m.update(marks)
    return arr(shown, {'i': i} if i is not None else None, marks=m, label=label)

# ---------------------------------------------------------------- Climbing Stairs
P('climbing-stairs', ['dynamic-programming', 'math'],
  """You are climbing a staircase with n steps. Each move climbs 1 or 2 steps. In how many distinct ways can you reach the top?""",
  [('n = 2', '2 (1+1, 2)'), ('n = 3', '3 (1+1+1, 1+2, 2+1)')],
  ['1 ≤ n ≤ 45'],
  ['1-D DP (Fibonacci)'], 'The last move was either 1 step or 2 steps, so ways(n) = ways(n − 1) + ways(n − 2). That is Fibonacci.',
  [
    A('Plain recursion', 'ways(n) = ways(n − 1) + ways(n − 2), with ways(0) = ways(1) = 1. Recomputes the same values over and over.', 'O(2ⁿ)', 'O(n) recursion', '''
      ways(n): if n <= 1: return 1
               return ways(n-1) + ways(n-2)''', '''
      public int climbStairs(int n) {
          if (n <= 1) return 1;
          return climbStairs(n - 1) + climbStairs(n - 2);
      }''', source=S_),
    A('Memoised recursion', 'Same recursion, but store each answer the first time it is computed.', 'O(n)', 'O(n)', '''
      memo = {}
      ways(n): if n <= 1: return 1
               if n in memo: return memo[n]
               memo[n] = ways(n-1) + ways(n-2); return memo[n]''', '''
      private final Map<Integer, Integer> memo = new HashMap<>();

      public int climbStairs(int n) {
          if (n <= 1) return 1;
          if (memo.containsKey(n)) return memo.get(n);
          int ways = climbStairs(n - 1) + climbStairs(n - 2);
          memo.put(n, ways);
          return ways;
      }''', source=S_),
    A('Bottom-up table', 'dp[i] = dp[i − 1] + dp[i − 2], filled from dp[0] = dp[1] = 1.', 'O(n)', 'O(n)', '''
      dp[0] = dp[1] = 1
      for i in 2..n: dp[i] = dp[i-1] + dp[i-2]
      return dp[n]''', '''
      public int climbStairs(int n) {
          int[] dp = new int[n + 1];
          dp[0] = 1;
          dp[1] = 1;
          for (int i = 2; i <= n; i++) dp[i] = dp[i - 1] + dp[i - 2];
          return dp[n];
      }''', source=S_),
    A('Two variables', 'Only the previous two values are needed. Slide them forward.', 'O(n)', 'O(1)', '''
      a = 1, b = 1          // ways(i-2), ways(i-1)
      repeat n - 1 times: (a, b) = (b, a + b)
      return b''', '''
      public int climbStairs(int n) {
          int a = 1, b = 1;
          for (int i = 2; i <= n; i++) {
              int next = a + b;
              a = b;
              b = next;
          }
          return b;
      }''', source=S_, optimal=True),
  ],
  ['Base case ways(0) = 1 (standing at the top already counts as one way) makes the recurrence work.'])
T('climbing-stairs', [('new C().climbStairs(2)', '2'), ('new C().climbStairs(3)', '3'), ('new C().climbStairs(1)', '1'), ('new C().climbStairs(10)', '89'), ('new C().climbStairs(30)', '1346269')])

dp = [1, 1] + [None] * 4; S = Steps()
S.add('dp[i] = ways to stand on step i. dp[0] = dp[1] = 1.', dp_row(dp))
for i in range(2, 6):
    dp[i] = dp[i - 1] + dp[i - 2]
    S.add(f'Step {i}: arrive from step {i - 1} or step {i - 2}. dp[{i}] = {dp[i - 1]} + {dp[i - 2]} = {dp[i]}.', dp_row(dp, i, {i - 1: 'window', i - 2: 'window'}))
S.add('5 steps → 8 ways.', dp_row(dp, marks={5: 'found'}))
save('climbing-stairs', 'n = 5', S, approach='Bottom-up table')

# ---------------------------------------------------------------- Min Cost Climbing Stairs
P('min-cost-climbing-stairs', ['dynamic-programming'],
  """cost[i] is the price of stepping on stair i. You may start on stair 0 or 1, and from each stair climb 1 or 2. Return the minimum cost to reach the top (just past the last stair).""",
  [('cost = [10,15,20]', '15'), ('cost = [1,100,1,1,1,100,1,1,100,1]', '6')],
  ['2 ≤ cost.length ≤ 1000', '0 ≤ cost[i] ≤ 999'],
  ['1-D DP'], 'The cheapest way to reach stair i is cost[i] plus the cheaper of reaching i − 1 or i − 2. The top is reached from either of the last two stairs.',
  [
    A('Plain recursion', 'minCost(i) = cost[i] + min(minCost(i − 1), minCost(i − 2)); answer = min of the last two.', 'O(2ⁿ)', 'O(n)', '''
      f(i): if i < 2: return cost[i]
            return cost[i] + min(f(i-1), f(i-2))
      return min(f(n-1), f(n-2))''', '''
      public int minCostClimbingStairs(int[] cost) {
          int n = cost.length;
          return Math.min(f(cost, n - 1), f(cost, n - 2));
      }

      private int f(int[] cost, int i) {
          if (i < 2) return cost[i];
          return cost[i] + Math.min(f(cost, i - 1), f(cost, i - 2));
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i).', 'O(n)', 'O(n)', '''
      same as recursion with memo[i]''', '''
      private int[] memo;

      public int minCostClimbingStairs(int[] cost) {
          int n = cost.length;
          memo = new int[n];
          Arrays.fill(memo, -1);
          return Math.min(f(cost, n - 1), f(cost, n - 2));
      }

      private int f(int[] cost, int i) {
          if (i < 2) return cost[i];
          if (memo[i] != -1) return memo[i];
          return memo[i] = cost[i] + Math.min(f(cost, i - 1), f(cost, i - 2));
      }''', source=S_),
    A('Bottom-up table', 'dp[i] = cost[i] + min(dp[i − 1], dp[i − 2]).', 'O(n)', 'O(n)', '''
      dp[0] = cost[0]; dp[1] = cost[1]
      for i in 2..n-1: dp[i] = cost[i] + min(dp[i-1], dp[i-2])
      return min(dp[n-1], dp[n-2])''', '''
      public int minCostClimbingStairs(int[] cost) {
          int n = cost.length;
          int[] dp = new int[n];
          dp[0] = cost[0];
          dp[1] = cost[1];
          for (int i = 2; i < n; i++) dp[i] = cost[i] + Math.min(dp[i - 1], dp[i - 2]);
          return Math.min(dp[n - 1], dp[n - 2]);
      }''', source=S_),
    A('Two variables', 'Keep only the last two dp values.', 'O(n)', 'O(1)', '''
      a = cost[0], b = cost[1]
      for i in 2..n-1: (a, b) = (b, cost[i] + min(a, b))
      return min(a, b)''', '''
      public int minCostClimbingStairs(int[] cost) {
          int a = cost[0], b = cost[1];
          for (int i = 2; i < cost.length; i++) {
              int c = cost[i] + Math.min(a, b);
              a = b;
              b = c;
          }
          return Math.min(a, b);
      }''', source=S_, optimal=True),
  ],
  ['The top is one past the last index; you do not pay to stand on it.'])
T('min-cost-climbing-stairs', [('new C().minCostClimbingStairs(a(10,15,20))', '15'), ('new C().minCostClimbingStairs(a(1,100,1,1,1,100,1,1,100,1))', '6'), ('new C().minCostClimbingStairs(a(0,0))', '0'), ('new C().minCostClimbingStairs(a(5,1))', '1')])

cost = [1, 100, 1, 1, 1, 100]; dp = [1, 100] + [None] * 4; S = Steps()
S.add('dp[i] = cheapest total that ends standing on stair i (including its cost).', arr(cost, label='cost'), dp_row(dp))
for i in range(2, 6):
    dp[i] = cost[i] + min(dp[i - 1], dp[i - 2]); src = i - 1 if dp[i - 1] <= dp[i - 2] else i - 2
    S.add(f'dp[{i}] = {cost[i]} + min({dp[i - 1]}, {dp[i - 2]}) = {dp[i]} (come from stair {src}).', arr(cost, marks={i: 'active'}, label='cost'), dp_row(dp, i, {src: 'window'}))
S.add(f'Top is reached from stair 4 or 5: min({dp[4]}, {dp[5]}) = {min(dp[4], dp[5])}.', arr(cost, label='cost'), dp_row(dp, marks={4: 'found'}))
save('min-cost-climbing-stairs', 'cost = [1,100,1,1,1,100]', S, approach='Bottom-up table')

# ---------------------------------------------------------------- House Robber
P('house-robber', ['dynamic-programming'],
  """Houses in a row hold nums[i] money. You cannot rob two adjacent houses. Return the most money you can rob.""",
  [('nums = [1,2,3,1]', '4 (1 + 3)'), ('nums = [2,7,9,3,1]', '12 (2 + 9 + 1)')],
  ['1 ≤ nums.length ≤ 100', '0 ≤ nums[i] ≤ 400'],
  ['1-D DP (take / skip)'], 'At house i: either skip it (best up to i − 1) or rob it (nums[i] + best up to i − 2). Take the larger.',
  [
    A('Plain recursion', 'best(i) = max(best(i − 1), nums[i] + best(i − 2)).', 'O(2ⁿ)', 'O(n)', '''
      best(i): if i < 0: return 0
               return max(best(i-1), nums[i] + best(i-2))''', '''
      public int rob(int[] nums) {
          return best(nums, nums.length - 1);
      }

      private int best(int[] nums, int i) {
          if (i < 0) return 0;
          return Math.max(best(nums, i - 1), nums[i] + best(nums, i - 2));
      }''', source=S_),
    A('Memoised recursion', 'Cache best(i).', 'O(n)', 'O(n)', '''
      same recursion with memo[i]''', '''
      private int[] memo;

      public int rob(int[] nums) {
          memo = new int[nums.length];
          Arrays.fill(memo, -1);
          return best(nums, nums.length - 1);
      }

      private int best(int[] nums, int i) {
          if (i < 0) return 0;
          if (memo[i] != -1) return memo[i];
          return memo[i] = Math.max(best(nums, i - 1), nums[i] + best(nums, i - 2));
      }''', source=S_),
    A('Bottom-up table', 'dp[i + 1] = max(dp[i], nums[i] + dp[i − 1]) with dp[0] = 0.', 'O(n)', 'O(n)', '''
      dp[0] = 0, dp[1] = nums[0]
      for i in 1..n-1: dp[i+1] = max(dp[i], nums[i] + dp[i-1])
      return dp[n]''', '''
      public int rob(int[] nums) {
          int n = nums.length;
          int[] dp = new int[n + 1];
          dp[1] = nums[0];
          for (int i = 1; i < n; i++) dp[i + 1] = Math.max(dp[i], nums[i] + dp[i - 1]);
          return dp[n];
      }''', source=S_),
    A('Two variables', 'prev2 = best up to i − 2, prev1 = best up to i − 1.', 'O(n)', 'O(1)', '''
      prev2 = 0, prev1 = 0
      for x in nums: (prev2, prev1) = (prev1, max(prev1, prev2 + x))
      return prev1''', '''
      public int rob(int[] nums) {
          int prev2 = 0, prev1 = 0;
          for (int x : nums) {
              int cur = Math.max(prev1, prev2 + x);
              prev2 = prev1;
              prev1 = cur;
          }
          return prev1;
      }''', source=S_, optimal=True),
  ],
  ['Greedy "take every other house" fails: [2,1,1,2] → best is 4 (first and last).'])
T('house-robber', [('new C().rob(a(1,2,3,1))', '4'), ('new C().rob(a(2,7,9,3,1))', '12'), ('new C().rob(a(5))', '5'), ('new C().rob(a(2,1,1,2))', '4')])

nums = [2, 7, 9, 3, 1]; S = Steps(); p2 = p1 = 0; best = []
S.add('At each house: skip it (keep best so far) or rob it (its money + best from two houses back).', arr(nums, label='money'), text('best so far', best))
for i, x in enumerate(nums):
    take, skip = p2 + x, p1
    cur = max(take, skip); best.append(cur)
    S.add(f'House {i} (${x}): rob → {p2} + {x} = {take}; skip → {skip}. Best = {cur}.', arr(nums, {'i': i}, marks={i: 'good' if take >= skip else 'muted'}, label='money'), dp_row(best, i, label='best up to here'))
    p2, p1 = p1, cur
S.add(f'Maximum loot: {p1}.', arr(nums, marks={0: 'found', 2: 'found', 4: 'found'}, label='money'), dp_row(best, marks={4: 'found'}, label='best up to here'))
save('house-robber', 'nums = [2,7,9,3,1]', S)

# ---------------------------------------------------------------- House Robber II
P('house-robber-ii', ['dynamic-programming'],
  """Same as House Robber, but the houses are in a circle: the first and last houses are adjacent. Return the most money you can rob.""",
  [('nums = [2,3,2]', '3'), ('nums = [1,2,3,1]', '4'), ('nums = [1,2,3]', '3')],
  ['1 ≤ nums.length ≤ 100'],
  ['1-D DP, run twice'], 'You can never rob both the first and the last house. So answer = max(rob houses 0..n−2, rob houses 1..n−1), each a normal House Robber.',
  [
    A('Recursion with a "took first" flag', 'Recurse over houses, remembering whether house 0 was robbed; if so, the last house is off limits.', 'O(2ⁿ)', 'O(n)', '''
      f(i, tookFirst): if i >= n or (i == n-1 and tookFirst): return 0
                       return max(f(i+1, tookFirst), nums[i] + f(i+2, tookFirst or i == 0))
      return f(0, false)''', '''
      public int rob(int[] nums) {
          if (nums.length == 1) return nums[0];
          return f(nums, 0, false);
      }

      private int f(int[] nums, int i, boolean tookFirst) {
          if (i >= nums.length || (i == nums.length - 1 && tookFirst)) return 0;
          return Math.max(f(nums, i + 1, tookFirst), nums[i] + f(nums, i + 2, tookFirst || i == 0));
      }''', source=S_),
    A('Memoised recursion with the flag', 'Cache f(i, tookFirst): 2n states.', 'O(n)', 'O(n)', '''
      same recursion with memo[i][flag]''', '''
      private int[][] memo;

      public int rob(int[] nums) {
          if (nums.length == 1) return nums[0];
          memo = new int[nums.length][2];
          for (int[] row : memo) Arrays.fill(row, -1);
          return f(nums, 0, 0);
      }

      private int f(int[] nums, int i, int tookFirst) {
          if (i >= nums.length || (i == nums.length - 1 && tookFirst == 1)) return 0;
          if (memo[i][tookFirst] != -1) return memo[i][tookFirst];
          int take = nums[i] + f(nums, i + 2, (tookFirst == 1 || i == 0) ? 1 : 0);
          return memo[i][tookFirst] = Math.max(f(nums, i + 1, tookFirst), take);
      }''', source=S_),
    A('Two linear passes', 'Run the O(1) House Robber on nums[0..n−2] and on nums[1..n−1]; return the larger. (n = 1 → nums[0].)', 'O(n)', 'O(1)', '''
      if n == 1: return nums[0]
      return max(line(0, n-2), line(1, n-1))
      line(lo, hi): prev2 = prev1 = 0
        for i in lo..hi: (prev2, prev1) = (prev1, max(prev1, prev2 + nums[i]))
        return prev1''', '''
      public int rob(int[] nums) {
          int n = nums.length;
          if (n == 1) return nums[0];
          return Math.max(line(nums, 0, n - 2), line(nums, 1, n - 1));
      }

      private int line(int[] nums, int lo, int hi) {
          int prev2 = 0, prev1 = 0;
          for (int i = lo; i <= hi; i++) {
              int cur = Math.max(prev1, prev2 + nums[i]);
              prev2 = prev1;
              prev1 = cur;
          }
          return prev1;
      }''', source=S_, optimal=True),
  ],
  ['A single house is a special case: both ranges would be empty.'])
T('house-robber-ii', [('new C().rob(a(2,3,2))', '3'), ('new C().rob(a(1,2,3,1))', '4'), ('new C().rob(a(1,2,3))', '3'), ('new C().rob(a(7))', '7'), ('new C().rob(a(200,3,140,20,10))', '340')])

nums = [2, 3, 2]; S = Steps()
S.add('Houses 0 and 2 are neighbours in the circle, so we cannot take both.', arr(nums, label='money'))
S.add('Pass 1: skip the last house, rob [2,3] in a line → best 3.', arr(nums, rng=(0, 1), marks={2: 'muted', 1: 'good'}, label='money'), best=3)
S.add('Pass 2: skip the first house, rob [3,2] in a line → best 3.', arr(nums, rng=(1, 2), marks={0: 'muted', 1: 'good'}, label='money'), best=3)
S.add('Answer = max(3, 3) = 3.', arr(nums, marks={1: 'found'}, label='money'), answer=3)
save('house-robber-ii', 'nums = [2,3,2]', S)

# ---------------------------------------------------------------- Longest Palindromic Substring
P('longest-palindromic-substring', ['dynamic-programming', 'two-pointers', 'string'],
  """Given a string s, return the longest substring of s that reads the same forwards and backwards.""",
  [('s = "babad"', '"bab" ("aba" is also valid)'), ('s = "cbbd"', '"bb"')],
  ['1 ≤ s.length ≤ 1000', 'Digits and English letters'],
  ['Expand around centre'], 'Every palindrome has a centre: a character (odd length) or a gap between two characters (even length). Expand from each of the 2n − 1 centres while the ends match.',
  [
    A('Check every substring', 'Try all O(n²) substrings and test each in O(n).', 'O(n³)', 'O(1)', '''
      for i, for j >= i:
        if j - i + 1 > best length and isPal(i, j): best = (i, j)''', '''
      public String longestPalindrome(String s) {
          int bestL = 0, bestR = 0;
          for (int i = 0; i < s.length(); i++)
              for (int j = i; j < s.length(); j++)
                  if (j - i > bestR - bestL && isPal(s, i, j)) {
                      bestL = i;
                      bestR = j;
                  }
          return s.substring(bestL, bestR + 1);
      }

      private boolean isPal(String s, int l, int r) {
          while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
          return true;
      }''', source=S_),
    A('DP table', 'pal[i][j] = s[i] == s[j] and (j − i < 3 or pal[i+1][j−1]). Fill from i = n−1 down so pal[i+1] is ready; track the longest true cell.', 'O(n²)', 'O(n²)', '''
      for i from n-1 down to 0, for j from i to n-1:
        pal[i][j] = s[i] == s[j] and (j - i < 3 or pal[i+1][j-1])
        if pal[i][j] and longer: best = (i, j)''', '''
      public String longestPalindrome(String s) {
          int n = s.length(), bestL = 0, bestR = 0;
          boolean[][] pal = new boolean[n][n];
          for (int i = n - 1; i >= 0; i--)
              for (int j = i; j < n; j++) {
                  pal[i][j] = s.charAt(i) == s.charAt(j) && (j - i < 3 || pal[i + 1][j - 1]);
                  if (pal[i][j] && j - i > bestR - bestL) {
                      bestL = i;
                      bestR = j;
                  }
              }
          return s.substring(bestL, bestR + 1);
      }''', source=S_),
    A('Expand around centre', 'For each i, expand from (i, i) and from (i, i + 1). Keep the longest window found.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        for (l, r) in [(i, i), (i, i+1)]:
          while l >= 0 and r < n and s[l] == s[r]: l -= 1; r += 1
          window is (l+1 .. r-1); keep the longest''', '''
      public String longestPalindrome(String s) {
          int bestL = 0, bestLen = 0;
          for (int i = 0; i < s.length(); i++)
              for (int k = 0; k < 2; k++) {
                  int l = i, r = i + k;
                  while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) {
                      l--;
                      r++;
                  }
                  if (r - l - 1 > bestLen) {
                      bestLen = r - l - 1;
                      bestL = l + 1;
                  }
              }
          return s.substring(bestL, bestL + bestLen);
      }''', source=S_, optimal=True),
  ],
  ['Do not forget even-length centres ("bb").', 'Manacher\'s algorithm is O(n) but is rarely expected in interviews.'])
T('longest-palindromic-substring', [('new C().longestPalindrome("cbbd")', 'bb'), ('new C().longestPalindrome("a")', 'a'), ('new C().longestPalindrome("forgeeksskeegfor")', 'geeksskeeg'), ('String r = new C().longestPalindrome("babad"); return r.equals("bab") || r.equals("aba");', 'true'), ('new C().longestPalindrome("racecar")', 'racecar')])

s = 'babad'; S = Steps(); best = (0, 0)
S.add('Try each centre (a letter, or the gap between two letters) and expand while both ends match.', arr(list(s)))
for i in range(len(s)):
    for k in range(2):
        l, r = i, i + k
        while l >= 0 and r < len(s) and s[l] == s[r]: l -= 1; r += 1
        if r - l - 1 > best[1] - best[0] + 1 - (1 if best == (0, 0) else 0) and r - l - 1 > 0:
            if r - l - 1 > best[1] - best[0] + 1 or best == (0, 0): best = (l + 1, r - 1)
        if k == 0 and r - l - 1 > 0:
            S.add(f'Centre "{s[i]}" at {i}: expands to "{s[l + 1:r]}".', arr(list(s), {'L': l + 1, 'R': r - 1}, rng=(l + 1, r - 1), marks={i: 'active'}), best='"' + s[best[0]:best[1] + 1] + '"')
S.add(f'Longest: "{s[best[0]:best[1] + 1]}".', arr(list(s), rng=best, marks={j: 'found' for j in range(best[0], best[1] + 1)}), best='"' + s[best[0]:best[1] + 1] + '"')
save('longest-palindromic-substring', 's = "babad"', S)

# ---------------------------------------------------------------- Palindromic Substrings
P('palindromic-substrings', ['dynamic-programming', 'two-pointers', 'string'],
  """Return how many substrings of s are palindromes. Substrings at different positions count separately even if they are equal.""",
  [('s = "abc"', '3'), ('s = "aaa"', '6')],
  ['1 ≤ s.length ≤ 1000'],
  ['Expand around centre'], 'Same centres as Longest Palindromic Substring, but every successful expansion step is one more palindrome to count.',
  [
    A('Check every substring', 'Test all O(n²) substrings in O(n) each.', 'O(n³)', 'O(1)', '''
      for i, for j >= i: if isPal(i, j): count += 1''', '''
      public int countSubstrings(String s) {
          int count = 0;
          for (int i = 0; i < s.length(); i++)
              for (int j = i; j < s.length(); j++)
                  if (isPal(s, i, j)) count++;
          return count;
      }

      private boolean isPal(String s, int l, int r) {
          while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
          return true;
      }''', source=S_),
    A('DP table', 'pal[i][j] as in the previous problem; count the true cells.', 'O(n²)', 'O(n²)', '''
      for i from n-1 down, j from i:
        pal[i][j] = s[i] == s[j] and (j - i < 3 or pal[i+1][j-1])
        if pal[i][j]: count += 1''', '''
      public int countSubstrings(String s) {
          int n = s.length(), count = 0;
          boolean[][] pal = new boolean[n][n];
          for (int i = n - 1; i >= 0; i--)
              for (int j = i; j < n; j++) {
                  pal[i][j] = s.charAt(i) == s.charAt(j) && (j - i < 3 || pal[i + 1][j - 1]);
                  if (pal[i][j]) count++;
              }
          return count;
      }''', source=S_),
    A('Expand around centre', 'For each of the 2n − 1 centres, expand while the ends match, adding 1 per step.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        count += expand(i, i) + expand(i, i+1)
      expand(l, r): c = 0
        while l >= 0 and r < n and s[l] == s[r]: c += 1; l -= 1; r += 1
        return c''', '''
      public int countSubstrings(String s) {
          int count = 0;
          for (int i = 0; i < s.length(); i++) count += expand(s, i, i) + expand(s, i, i + 1);
          return count;
      }

      private int expand(String s, int l, int r) {
          int c = 0;
          while (l >= 0 && r < s.length() && s.charAt(l) == s.charAt(r)) {
              c++;
              l--;
              r++;
          }
          return c;
      }''', source=S_, optimal=True),
  ],
  ['Each single letter is a palindrome, so the answer is at least n.'])
T('palindromic-substrings', [('new C().countSubstrings("abc")', '3'), ('new C().countSubstrings("aaa")', '6'), ('new C().countSubstrings("a")', '1'), ('new C().countSubstrings("abba")', '6')])

s = 'aaa'; S = Steps(); count = 0
S.add('Every centre that expands successfully adds one palindrome per step.', arr(list(s)), count=0)
for i in range(3):
    for k in range(2):
        l, r = i, i + k
        while l >= 0 and r < 3 and s[l] == s[r]:
            count += 1
            S.add(f'Centre {"at " + str(i) if k == 0 else f"between {i} and {i + 1}"}: "{s[l:r + 1]}" is a palindrome. Count = {count}.', arr(list(s), rng=(l, r), marks={j: 'good' for j in range(l, r + 1)}), count=count)
            l -= 1; r += 1
S.add(f'Total: {count}.', arr(list(s), marks={0: 'found', 1: 'found', 2: 'found'}), count=count)
save('palindromic-substrings', 's = "aaa"', S)

# ---------------------------------------------------------------- Decode Ways
P('decode-ways', ['dynamic-programming', 'string'],
  """A message of letters A–Z was encoded as numbers ('A' → "1", …, 'Z' → "26"). Given the digit string, return how many ways it can be decoded. "06" is not a valid code for 6.""",
  [('s = "12"', '2 ("AB" or "L")'), ('s = "226"', '3 (2 2 6, 22 6, 2 26)'), ('s = "06"', '0')],
  ['1 ≤ s.length ≤ 100', 'Digits only, may contain leading zeros'],
  ['1-D DP'], 'ways(i) = (s[i] is 1–9 ? ways(i + 1) : 0) + (s[i..i+1] is 10–26 ? ways(i + 2) : 0). Like climbing stairs with conditions.',
  [
    A('Plain recursion', 'From index i, take one digit if it is not 0, and two digits if they form 10–26.', 'O(2ⁿ)', 'O(n)', '''
      f(i): if i == n: return 1
            if s[i] == '0': return 0
            res = f(i+1)
            if i+1 < n and s[i..i+1] <= "26": res += f(i+2)
            return res''', '''
      public int numDecodings(String s) {
          return f(s, 0);
      }

      private int f(String s, int i) {
          if (i == s.length()) return 1;
          if (s.charAt(i) == '0') return 0;
          int res = f(s, i + 1);
          if (i + 1 < s.length() && Integer.parseInt(s.substring(i, i + 2)) <= 26) res += f(s, i + 2);
          return res;
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i).', 'O(n)', 'O(n)', '''
      same as recursion with memo[i]''', '''
      private Integer[] memo;

      public int numDecodings(String s) {
          memo = new Integer[s.length()];
          return f(s, 0);
      }

      private int f(String s, int i) {
          if (i == s.length()) return 1;
          if (s.charAt(i) == '0') return 0;
          if (memo[i] != null) return memo[i];
          int res = f(s, i + 1);
          if (i + 1 < s.length() && Integer.parseInt(s.substring(i, i + 2)) <= 26) res += f(s, i + 2);
          return memo[i] = res;
      }''', source=S_),
    A('Bottom-up table', 'dp[i] = ways to decode s[i..]. dp[n] = 1, fill right to left.', 'O(n)', 'O(n)', '''
      dp[n] = 1
      for i from n-1 down to 0:
        if s[i] == '0': dp[i] = 0; continue
        dp[i] = dp[i+1] + (two-digit 10..26 ? dp[i+2] : 0)
      return dp[0]''', '''
      public int numDecodings(String s) {
          int n = s.length();
          int[] dp = new int[n + 1];
          dp[n] = 1;
          for (int i = n - 1; i >= 0; i--) {
              if (s.charAt(i) == '0') continue;
              dp[i] = dp[i + 1];
              if (i + 1 < n && (s.charAt(i) == '1' || (s.charAt(i) == '2' && s.charAt(i + 1) <= '6'))) dp[i] += dp[i + 2];
          }
          return dp[0];
      }''', source=S_),
    A('Two variables', 'Only dp[i + 1] and dp[i + 2] are needed.', 'O(n)', 'O(1)', '''
      one = 1 (dp[i+1]), two = 0 (dp[i+2])
      for i from n-1 down:
        cur = s[i] == '0' ? 0 : one + (valid pair ? two : 0)
        (two, one) = (one, cur)
      return one''', '''
      public int numDecodings(String s) {
          int one = 1, two = 0;
          for (int i = s.length() - 1; i >= 0; i--) {
              int cur = 0;
              if (s.charAt(i) != '0') {
                  cur = one;
                  if (i + 1 < s.length() && (s.charAt(i) == '1' || (s.charAt(i) == '2' && s.charAt(i + 1) <= '6'))) cur += two;
              }
              two = one;
              one = cur;
          }
          return one;
      }''', source=S_, optimal=True),
  ],
  ['A "0" can only be the second digit of 10 or 20.', '"27" and above are not a valid pair.'])
T('decode-ways', [('new C().numDecodings("12")', '2'), ('new C().numDecodings("226")', '3'), ('new C().numDecodings("06")', '0'), ('new C().numDecodings("10")', '1'), ('new C().numDecodings("2101")', '1'), ('new C().numDecodings("11106")', '2')])

s = '226'; dp = [None, None, None, 1]; S = Steps()
S.add('dp[i] = ways to decode s[i..]. Empty suffix: 1 way.', arr(list(s), label='s'), dp_row(dp))
for i in range(2, -1, -1):
    one = dp[i + 1]; pair = i + 1 < 3 and 10 <= int(s[i:i + 2]) <= 26
    dp[i] = (one if s[i] != '0' else 0) + (dp[i + 2] if pair else 0)
    S.add(f'i = {i}: "{s[i]}" alone → dp[{i + 1}] = {one}' + (f'; "{s[i:i + 2]}" is a letter → + dp[{i + 2}] = {dp[i + 2]}' if pair else '') + f'. dp[{i}] = {dp[i]}.', arr(list(s), rng=(i, i + 1) if pair else (i, i), marks={i: 'active'}, label='s'), dp_row(dp, i))
S.add('3 decodings: BBF, VF, BZ.', arr(list(s), label='s'), dp_row(dp, marks={0: 'found'}))
save('decode-ways', 's = "226"', S, approach='Bottom-up table')

# ---------------------------------------------------------------- Coin Change
P('coin-change', ['dynamic-programming', 'bfs'],
  """Given coin denominations (unlimited of each) and an amount, return the fewest coins that make the amount, or −1 if it cannot be made.""",
  [('coins = [1,2,5], amount = 11', '3 (5 + 5 + 1)'), ('coins = [2], amount = 3', '-1'), ('coins = [1], amount = 0', '0')],
  ['1 ≤ coins.length ≤ 12', '0 ≤ amount ≤ 10⁴'],
  ['Unbounded knapsack DP'], 'dp[a] = fewest coins for amount a = 1 + min over coins c of dp[a − c]. Greedy (biggest coin first) does not work in general.',
  [
    A('Plain recursion', 'Try every coin as the last one.', 'O(cᵃ)', 'O(a)', '''
      f(a): if a == 0: return 0; if a < 0: return ∞
            return 1 + min(f(a - c) for c in coins)''', '''
      public int coinChange(int[] coins, int amount) {
          int res = f(coins, amount);
          return res >= Integer.MAX_VALUE / 2 ? -1 : res;
      }

      private int f(int[] coins, int a) {
          if (a == 0) return 0;
          if (a < 0) return Integer.MAX_VALUE / 2;
          int best = Integer.MAX_VALUE / 2;
          for (int c : coins) best = Math.min(best, 1 + f(coins, a - c));
          return best;
      }''', source=S_),
    A('Memoised recursion', 'Cache f(a).', 'O(a · c)', 'O(a)', '''
      same recursion with memo[a]''', '''
      private int[] memo;

      public int coinChange(int[] coins, int amount) {
          memo = new int[amount + 1];
          Arrays.fill(memo, -2);
          return f(coins, amount);
      }

      private int f(int[] coins, int a) {
          if (a == 0) return 0;
          if (memo[a] != -2) return memo[a];
          int best = Integer.MAX_VALUE;
          for (int c : coins) {
              if (c > a) continue;
              int sub = f(coins, a - c);
              if (sub != -1) best = Math.min(best, sub + 1);
          }
          return memo[a] = best == Integer.MAX_VALUE ? -1 : best;
      }''', source=S_),
    A('BFS over amounts', 'Level k of a BFS from 0 = amounts reachable with k coins. The first level that hits the target is the answer.', 'O(a · c)', 'O(a)', '''
      queue = [0]; seen = {0}; coinsUsed = 0
      while queue:
        coinsUsed += 1
        for each x in level, for c in coins:
          y = x + c; if y == amount: return coinsUsed
          if y < amount and y not seen: seen.add(y); push y
      return amount == 0 ? 0 : -1''', '''
      public int coinChange(int[] coins, int amount) {
          if (amount == 0) return 0;
          boolean[] seen = new boolean[amount + 1];
          Deque<Integer> q = new ArrayDeque<>();
          q.add(0);
          for (int used = 1; !q.isEmpty(); used++) {
              for (int size = q.size(); size > 0; size--) {
                  int x = q.poll();
                  for (int c : coins) {
                      long y = (long) x + c;
                      if (y == amount) return used;
                      if (y < amount && !seen[(int) y]) {
                          seen[(int) y] = true;
                          q.add((int) y);
                      }
                  }
              }
          }
          return -1;
      }''', source=S_),
    A('Bottom-up DP', 'dp[0] = 0, others start at amount + 1 (acts as ∞). For each amount, try every coin.', 'O(a · c)', 'O(a)', '''
      dp = [amount + 1] * (amount + 1); dp[0] = 0
      for a in 1..amount:
        for c in coins: if c <= a: dp[a] = min(dp[a], dp[a-c] + 1)
      return dp[amount] > amount ? -1 : dp[amount]''', '''
      public int coinChange(int[] coins, int amount) {
          int[] dp = new int[amount + 1];
          Arrays.fill(dp, amount + 1);
          dp[0] = 0;
          for (int a = 1; a <= amount; a++)
              for (int c : coins)
                  if (c <= a) dp[a] = Math.min(dp[a], dp[a - c] + 1);
          return dp[amount] > amount ? -1 : dp[amount];
      }''', source=S_, optimal=True),
  ],
  ['Use amount + 1 as "infinity" so +1 never overflows.', 'Greedy fails: coins [1,3,4], amount 6 → greedy 4+1+1 = 3 coins, best 3+3 = 2.'])
T('coin-change', [('new C().coinChange(a(1,2,5),11)', '3'), ('new C().coinChange(a(2),3)', '-1'), ('new C().coinChange(a(1),0)', '0'), ('new C().coinChange(a(1,3,4),6)', '2'), ('new C().coinChange(a(186,419,83,408),6249)', '20')])

coins = [1, 3, 4]; amt = 6; dp = [0] + [None] * amt; S = Steps()
S.add('dp[a] = fewest coins for amount a. dp[0] = 0. Coins: 1, 3, 4.', dp_row(dp))
for a in range(1, amt + 1):
    opts = [(dp[a - c] + 1, c) for c in coins if c <= a]
    best, c = min(opts); dp[a] = best
    S.add(f'dp[{a}] = min(' + ', '.join(f'dp[{a - cc}]+1' for _, cc in opts) + f') = {best} (last coin {c}).', dp_row(dp, a, {a - c: 'window'}))
S.add('6 = 3 + 3: two coins. (Greedy 4 + 1 + 1 would use three.)', dp_row(dp, marks={6: 'found'}))
save('coin-change', 'coins = [1,3,4], amount = 6', S)

# ---------------------------------------------------------------- Maximum Product Subarray
P('maximum-product-subarray', ['dynamic-programming', 'array'],
  """Given an integer array, return the largest product of a contiguous non-empty subarray.""",
  [('nums = [2,3,-2,4]', '6 ([2,3])'), ('nums = [-2,0,-1]', '0')],
  ['1 ≤ nums.length ≤ 2·10⁴', '−10 ≤ nums[i] ≤ 10', 'The answer fits in a 32-bit int'],
  ['Track max and min'], 'A negative number flips the biggest product into the smallest and vice versa. So carry both the max and the min product ending here.',
  [
    A('Every subarray', 'For each start, multiply forward and track the best.', 'O(n²)', 'O(1)', '''
      for i: prod = 1
        for j from i: prod *= nums[j]; best = max(best, prod)''', '''
      public int maxProduct(int[] nums) {
          int best = Integer.MIN_VALUE;
          for (int i = 0; i < nums.length; i++) {
              int prod = 1;
              for (int j = i; j < nums.length; j++) {
                  prod *= nums[j];
                  best = Math.max(best, prod);
              }
          }
          return best;
      }''', source=S_),
    A('Prefix and suffix products', 'The best subarray (between zeros) starts at the left end or ends at the right end. Scan prefix products from the left and from the right, resetting to 1 after a zero.', 'O(n)', 'O(1)', '''
      pre = suf = 1
      for i in 0..n-1:
        pre = (pre == 0 ? 1 : pre) * nums[i]
        suf = (suf == 0 ? 1 : suf) * nums[n-1-i]
        best = max(best, pre, suf)''', '''
      public int maxProduct(int[] nums) {
          int n = nums.length, pre = 1, suf = 1, best = Integer.MIN_VALUE;
          for (int i = 0; i < n; i++) {
              pre = (pre == 0 ? 1 : pre) * nums[i];
              suf = (suf == 0 ? 1 : suf) * nums[n - 1 - i];
              best = Math.max(best, Math.max(pre, suf));
          }
          return best;
      }''', source=S_),
    A('Track max and min ending here', 'At each x: candidates are x, x·max, x·min. New max and min are the largest and smallest of those.', 'O(n)', 'O(1)', '''
      hi = lo = best = nums[0]
      for x in nums[1..]:
        (hi, lo) = (max(x, x*hi, x*lo), min(x, x*hi, x*lo))
        best = max(best, hi)''', '''
      public int maxProduct(int[] nums) {
          int hi = nums[0], lo = nums[0], best = nums[0];
          for (int i = 1; i < nums.length; i++) {
              int x = nums[i];
              int a = x * hi, b = x * lo;
              hi = Math.max(x, Math.max(a, b));
              lo = Math.min(x, Math.min(a, b));
              best = Math.max(best, hi);
          }
          return best;
      }''', source=S_, optimal=True),
  ],
  ['Compute both new values from the OLD hi and lo (use temporaries).', 'A zero resets everything; the x candidate handles that.'])
T('maximum-product-subarray', [('new C().maxProduct(a(2,3,-2,4))', '6'), ('new C().maxProduct(a(-2,0,-1))', '0'), ('new C().maxProduct(a(-2,3,-4))', '24'), ('new C().maxProduct(a(-3))', '-3'), ('new C().maxProduct(a(0,2))', '2')])

nums = [2, 3, -2, 4, -1]; S = Steps(); hi = lo = best = nums[0]
S.add('Carry the max and the min product of a subarray ending here (a negative flips them).', arr(nums, {'i': 0}, marks={0: 'active'}), hi=hi, lo=lo, best=best)
for i in range(1, len(nums)):
    x = nums[i]; c = (x, x * hi, x * lo); hi, lo = max(c), min(c); best = max(best, hi)
    S.add(f'x = {x}: candidates {x}, {x}×max, {x}×min = {list(c)}. max = {hi}, min = {lo}.', arr(nums, {'i': i}, marks={i: 'active'}), hi=hi, lo=lo, best=best)
S.add(f'Best product: {best} (the whole array: the two negatives cancel).', arr(nums, rng=(0, 4), marks={j: 'found' for j in range(5)}), best=best)
save('maximum-product-subarray', 'nums = [2,3,-2,4,-1]', S)

# ---------------------------------------------------------------- Word Break
P('word-break', ['dynamic-programming', 'string', 'hash-table'],
  """Given a string s and a dictionary of words, return true if s can be split into a sequence of one or more dictionary words (words may be reused).""",
  [('s = "leetcode", wordDict = ["leet","code"]', 'true'), ('s = "applepenapple", wordDict = ["apple","pen"]', 'true'), ('s = "catsandog", wordDict = ["cats","dog","sand","and","cat"]', 'false')],
  ['1 ≤ s.length ≤ 300', '1 ≤ wordDict.length ≤ 1000', '1 ≤ word length ≤ 20'],
  ['1-D DP over prefixes'], 'dp[i] = can s[0..i) be split. dp[i] is true if some word w ends at i and dp[i − |w|] is true.',
  [
    A('Plain recursion', 'From position start, try every dictionary word that matches here and recurse.', 'O(2ⁿ)', 'O(n)', '''
      f(start): if start == n: return true
        for w in dict: if s starts with w at start and f(start + len(w)): return true
        return false''', '''
      public boolean wordBreak(String s, List<String> wordDict) {
          return f(s, 0, wordDict);
      }

      private boolean f(String s, int start, List<String> dict) {
          if (start == s.length()) return true;
          for (String w : dict)
              if (s.startsWith(w, start) && f(s, start + w.length(), dict)) return true;
          return false;
      }''', source=S_),
    A('Memoised recursion', 'Cache f(start).', 'O(n · m · L)', 'O(n)', '''
      same recursion with memo[start]''', '''
      private Boolean[] memo;

      public boolean wordBreak(String s, List<String> wordDict) {
          memo = new Boolean[s.length()];
          return f(s, 0, wordDict);
      }

      private boolean f(String s, int start, List<String> dict) {
          if (start == s.length()) return true;
          if (memo[start] != null) return memo[start];
          for (String w : dict)
              if (s.startsWith(w, start) && f(s, start + w.length(), dict)) return memo[start] = true;
          return memo[start] = false;
      }''', source=S_),
    A('Bottom-up DP', 'dp[0] = true. For each end i, try each word w: if s ends with w at i and dp[i − |w|], set dp[i].', 'O(n · m · L)', 'O(n)', '''
      dp[0] = true
      for i in 1..n:
        for w in dict:
          if len(w) <= i and dp[i - len(w)] and s[i-len(w)..i) == w: dp[i] = true; break
      return dp[n]''', '''
      public boolean wordBreak(String s, List<String> wordDict) {
          int n = s.length();
          boolean[] dp = new boolean[n + 1];
          dp[0] = true;
          for (int i = 1; i <= n; i++)
              for (String w : wordDict) {
                  int start = i - w.length();
                  if (start >= 0 && dp[start] && s.startsWith(w, start)) {
                      dp[i] = true;
                      break;
                  }
              }
          return dp[n];
      }''', source=S_, optimal=True),
  ],
  ['dp has n + 1 entries: dp[0] is the empty prefix.', 'Checking dp[start] before comparing strings skips most work.'])
T('word-break', [('new C().wordBreak("leetcode",ls("leet","code"))', 'true'), ('new C().wordBreak("applepenapple",ls("apple","pen"))', 'true'), ('new C().wordBreak("catsandog",ls("cats","dog","sand","and","cat"))', 'false'), ('new C().wordBreak("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaab",ls("a","aa","aaa","aaaa"))', 'false')])

s = 'leetcode'; words = ['leet', 'code']; dp = [True] + [False] * 8; S = Steps()
S.add('dp[i] = can the first i letters be split. dp[0] = true (empty).', arr(list(s), label='s'), dp_row(['T' if v else 'F' for v in dp]))
for i in range(1, 9):
    for w in words:
        st0 = i - len(w)
        if st0 >= 0 and dp[st0] and s[st0:i] == w:
            dp[i] = True
            S.add(f'i = {i}: "{w}" ends here and dp[{st0}] is true → dp[{i}] = true.', arr(list(s), rng=(st0, i - 1), marks={j: 'good' for j in range(st0, i)}, label='s'), dp_row(['T' if v else 'F' for v in dp], i, {st0: 'window'}))
S.add('dp[8] is true: "leet" + "code".', arr(list(s), label='s'), dp_row(['T' if v else 'F' for v in dp], marks={8: 'found'}))
save('word-break', 's = "leetcode"', S)

# ---------------------------------------------------------------- Longest Increasing Subsequence
P('longest-increasing-subsequence', ['dynamic-programming', 'binary-search'],
  """Given an integer array, return the length of the longest strictly increasing subsequence (elements in order, not necessarily adjacent).""",
  [('nums = [10,9,2,5,3,7,101,18]', '4 ([2,3,7,101])'), ('nums = [0,1,0,3,2,3]', '4'), ('nums = [7,7,7,7]', '1')],
  ['1 ≤ nums.length ≤ 2500'],
  ['DP, then patience sorting'], 'tails[k] = the smallest possible tail of an increasing subsequence of length k + 1. Each number either extends the longest one or replaces the first tail ≥ it (binary search).',
  [
    A('Recursion (take / skip)', 'At each index, skip it or take it if it is bigger than the last taken.', 'O(2ⁿ)', 'O(n)', '''
      f(i, prevIdx): if i == n: return 0
        res = f(i+1, prevIdx)
        if prevIdx == -1 or nums[i] > nums[prevIdx]: res = max(res, 1 + f(i+1, i))
        return res''', '''
      public int lengthOfLIS(int[] nums) {
          return f(nums, 0, -1);
      }

      private int f(int[] nums, int i, int prev) {
          if (i == nums.length) return 0;
          int res = f(nums, i + 1, prev);
          if (prev == -1 || nums[i] > nums[prev]) res = Math.max(res, 1 + f(nums, i + 1, i));
          return res;
      }''', source=S_),
    A('O(n²) DP', 'dp[i] = longest increasing subsequence ending at i = 1 + max dp[j] for j < i with nums[j] < nums[i].', 'O(n²)', 'O(n)', '''
      dp = [1] * n
      for i: for j < i: if nums[j] < nums[i]: dp[i] = max(dp[i], dp[j] + 1)
      return max(dp)''', '''
      public int lengthOfLIS(int[] nums) {
          int n = nums.length, best = 1;
          int[] dp = new int[n];
          Arrays.fill(dp, 1);
          for (int i = 1; i < n; i++) {
              for (int j = 0; j < i; j++)
                  if (nums[j] < nums[i]) dp[i] = Math.max(dp[i], dp[j] + 1);
              best = Math.max(best, dp[i]);
          }
          return best;
      }''', source=S_),
    A('Tails + binary search', 'Keep tails sorted. For each x, binary-search the first tail ≥ x; replace it, or append x if none. The answer is tails.length.', 'O(n log n)', 'O(n)', '''
      tails = []
      for x in nums:
        i = first index with tails[i] >= x
        if i == len(tails): tails.add(x) else tails[i] = x
      return len(tails)''', '''
      public int lengthOfLIS(int[] nums) {
          int[] tails = new int[nums.length];
          int size = 0;
          for (int x : nums) {
              int lo = 0, hi = size;
              while (lo < hi) {
                  int mid = (lo + hi) / 2;
                  if (tails[mid] < x) lo = mid + 1;
                  else hi = mid;
              }
              tails[lo] = x;
              if (lo == size) size++;
          }
          return size;
      }''', source=S_, optimal=True),
  ],
  ['tails is not itself a valid subsequence; only its length is meaningful.', 'Strictly increasing: search for the first tail ≥ x (not > x).'])
T('longest-increasing-subsequence', [('new C().lengthOfLIS(a(10,9,2,5,3,7,101,18))', '4'), ('new C().lengthOfLIS(a(0,1,0,3,2,3))', '4'), ('new C().lengthOfLIS(a(7,7,7,7))', '1'), ('new C().lengthOfLIS(a(4,10,4,3,8,9))', '3')])

nums = [10, 9, 2, 5, 3, 7, 101, 18]; tails = []; S = Steps()
S.add('tails[k] = smallest tail of any increasing subsequence of length k + 1.', arr(nums), text('tails', tails))
for i, x in enumerate(nums):
    k = bisect.bisect_left(tails, x)
    if k == len(tails): tails.append(x); msg = f'{x} is bigger than every tail: append. Length {len(tails)}.'
    else: old = tails[k]; tails[k] = x; msg = f'{x} replaces {old} at position {k} (a smaller tail for length {k + 1}).'
    S.add(msg, arr(nums, {'i': i}, marks={i: 'active'}), arr(tails, marks={k: 'active'}, label='tails'))
S.add(f'Length of the LIS = {len(tails)}.', arr(nums), arr(tails, marks={j: 'found' for j in range(len(tails))}, label='tails'), answer=len(tails))
save('longest-increasing-subsequence', 'nums = [10,9,2,5,3,7,101,18]', S)

# ---------------------------------------------------------------- Partition Equal Subset Sum
P('partition-equal-subset-sum', ['dynamic-programming'],
  """Return true if the array can be split into two subsets with equal sums.""",
  [('nums = [1,5,11,5]', 'true ([1,5,5] and [11])'), ('nums = [1,2,3,5]', 'false')],
  ['1 ≤ nums.length ≤ 200', '1 ≤ nums[i] ≤ 100'],
  ['0/1 knapsack'], 'If the total is odd, no. Otherwise the question is whether some subset sums to total / 2: a 0/1 knapsack over reachable sums.',
  [
    A('Plain recursion', 'For each number, include it in the target subset or not.', 'O(2ⁿ)', 'O(n)', '''
      if total odd: return false
      f(i, t): if t == 0: return true; if i == n or t < 0: return false
               return f(i+1, t - nums[i]) or f(i+1, t)''', '''
      public boolean canPartition(int[] nums) {
          int total = 0;
          for (int x : nums) total += x;
          if (total % 2 == 1) return false;
          return f(nums, 0, total / 2);
      }

      private boolean f(int[] nums, int i, int t) {
          if (t == 0) return true;
          if (i == nums.length || t < 0) return false;
          return f(nums, i + 1, t - nums[i]) || f(nums, i + 1, t);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, t): at most n · target states.', 'O(n · target)', 'O(n · target)', '''
      same recursion with memo[i][t]''', '''
      private Boolean[][] memo;

      public boolean canPartition(int[] nums) {
          int total = 0;
          for (int x : nums) total += x;
          if (total % 2 == 1) return false;
          memo = new Boolean[nums.length][total / 2 + 1];
          return f(nums, 0, total / 2);
      }

      private boolean f(int[] nums, int i, int t) {
          if (t == 0) return true;
          if (i == nums.length || t < 0) return false;
          if (memo[i][t] != null) return memo[i][t];
          return memo[i][t] = f(nums, i + 1, t - nums[i]) || f(nums, i + 1, t);
      }''', source=S_),
    A('Set of reachable sums', 'Start with {0}. For each number, add x to every sum in the set (into a new set). Check whether target appears.', 'O(n · target)', 'O(target)', '''
      sums = {0}
      for x in nums: sums = sums ∪ {s + x for s in sums if s + x <= target}
      return target in sums''', '''
      public boolean canPartition(int[] nums) {
          int total = 0;
          for (int x : nums) total += x;
          if (total % 2 == 1) return false;
          int target = total / 2;
          Set<Integer> sums = new HashSet<>(List.of(0));
          for (int x : nums) {
              Set<Integer> next = new HashSet<>(sums);
              for (int s : sums) if (s + x <= target) next.add(s + x);
              sums = next;
              if (sums.contains(target)) return true;
          }
          return sums.contains(target);
      }''', source=S_),
    A('1-D boolean DP', 'dp[s] = some subset of the numbers so far sums to s. For each x, update s from target DOWN to x: dp[s] |= dp[s − x].', 'O(n · target)', 'O(target)', '''
      dp[0] = true
      for x in nums:
        for s from target down to x: dp[s] = dp[s] or dp[s - x]
      return dp[target]''', '''
      public boolean canPartition(int[] nums) {
          int total = 0;
          for (int x : nums) total += x;
          if (total % 2 == 1) return false;
          int target = total / 2;
          boolean[] dp = new boolean[target + 1];
          dp[0] = true;
          for (int x : nums)
              for (int s = target; s >= x; s--)
                  dp[s] = dp[s] || dp[s - x];
          return dp[target];
      }''', source=S_, optimal=True),
  ],
  ['Loop sums downwards so each number is used at most once (upwards would reuse it).', 'Odd total → false immediately.'])
T('partition-equal-subset-sum', [('new C().canPartition(a(1,5,11,5))', 'true'), ('new C().canPartition(a(1,2,3,5))', 'false'), ('new C().canPartition(a(2,2))', 'true'), ('new C().canPartition(a(1))', 'false'), ('new C().canPartition(a(3,3,3,4,5))', 'true')])

nums = [1, 5, 11, 5]; target = 11; dp = [True] + [False] * target; S = Steps()
S.add('Total 22, so we need a subset summing to 11. dp[s] = sum s is reachable.', arr(nums, label='nums'), arr(['T' if v else '·' for v in dp], marks={0: 'done'}, label='dp[0..11]'))
for i, x in enumerate(nums):
    new = []
    for s in range(target, x - 1, -1):
        if not dp[s] and dp[s - x]: dp[s] = True; new.append(s)
    S.add(f'Use {x}: newly reachable sums {sorted(new)}.' + (' 11 reached!' if 11 in new else ''), arr(nums, {'i': i}, marks={i: 'active'}, label='nums'), arr(['T' if v else '·' for v in dp], marks={**{s: 'done' for s in range(target + 1) if dp[s]}, **{s: 'active' for s in new}}, label='dp[0..11]'))
S.add('dp[11] is true: [11] vs [1,5,5].', arr(nums, label='nums'), arr(['T' if v else '·' for v in dp], marks={11: 'found'}, label='dp[0..11]'))
save('partition-equal-subset-sum', 'nums = [1,5,11,5]', S)
