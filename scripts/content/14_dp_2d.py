import os, sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, grid, save

S_ = 'added'

def table(dp, active=None, deps=(), found=None, label='dp'):
    cells = [['·' if v is None else v for v in row] for row in dp]
    m = {(r, c): 'done' for r, row in enumerate(dp) for c, v in enumerate(row) if v is not None}
    for d in deps: m[d] = 'window'
    if active: m[active] = 'active'
    if found: m[found] = 'found'
    return grid(cells, m, label=label)

# ---------------------------------------------------------------- Unique Paths
P('unique-paths', ['dynamic-programming', 'math', 'combinatorics'],
  """A robot starts at the top-left of an m×n grid and can only move right or down. How many distinct paths reach the bottom-right corner?""",
  [('m = 3, n = 7', '28'), ('m = 3, n = 2', '3')],
  ['1 ≤ m, n ≤ 100', 'The answer fits in a 32-bit int'],
  ['2-D grid DP'], 'Paths into a cell come from above or from the left: paths(r, c) = paths(r − 1, c) + paths(r, c − 1). The first row and column have exactly one path.',
  [
    A('Plain recursion', 'f(r, c) = f(r − 1, c) + f(r, c − 1), with 1 on the top row and left column.', 'O(2^(m+n))', 'O(m + n)', '''
      f(r, c): if r == 0 or c == 0: return 1
               return f(r-1, c) + f(r, c-1)
      return f(m-1, n-1)''', '''
      public int uniquePaths(int m, int n) {
          if (m == 1 || n == 1) return 1;
          return uniquePaths(m - 1, n) + uniquePaths(m, n - 1);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(r, c).', 'O(m·n)', 'O(m·n)', '''
      same recursion with memo[r][c]''', '''
      private int[][] memo;

      public int uniquePaths(int m, int n) {
          memo = new int[m][n];
          return f(m - 1, n - 1);
      }

      private int f(int r, int c) {
          if (r == 0 || c == 0) return 1;
          if (memo[r][c] != 0) return memo[r][c];
          return memo[r][c] = f(r - 1, c) + f(r, c - 1);
      }''', source=S_),
    A('2-D table', 'Fill dp row by row: first row and column are 1, every other cell is above + left.', 'O(m·n)', 'O(m·n)', '''
      dp[r][0] = dp[0][c] = 1
      for r in 1..m-1, c in 1..n-1: dp[r][c] = dp[r-1][c] + dp[r][c-1]
      return dp[m-1][n-1]''', '''
      public int uniquePaths(int m, int n) {
          int[][] dp = new int[m][n];
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  dp[r][c] = (r == 0 || c == 0) ? 1 : dp[r - 1][c] + dp[r][c - 1];
          return dp[m - 1][n - 1];
      }''', source=S_),
    A('One row', 'Keep a single row; row[c] += row[c − 1] turns "above" into "above + left" in place.', 'O(m·n)', 'O(n)', '''
      row = [1] * n
      repeat m - 1 times: for c in 1..n-1: row[c] += row[c-1]
      return row[n-1]''', '''
      public int uniquePaths(int m, int n) {
          int[] row = new int[n];
          Arrays.fill(row, 1);
          for (int r = 1; r < m; r++)
              for (int c = 1; c < n; c++) row[c] += row[c - 1];
          return row[n - 1];
      }''', source=S_),
    A('Combinatorics', 'Every path is m − 1 downs and n − 1 rights in some order: C(m + n − 2, m − 1). Multiply and divide step by step to stay exact.', 'O(min(m, n))', 'O(1)', '''
      k = min(m, n) - 1; N = m + n - 2; res = 1
      for i in 1..k: res = res * (N - k + i) / i
      return res''', '''
      public int uniquePaths(int m, int n) {
          int k = Math.min(m, n) - 1, N = m + n - 2;
          long res = 1;
          for (int i = 1; i <= k; i++) res = res * (N - k + i) / i;
          return (int) res;
      }''', source=S_, optimal=True),
  ],
  ['In the formula, multiply before dividing; each partial product is itself a binomial coefficient, so it divides exactly.'])
T('unique-paths', [('new C().uniquePaths(3,7)', '28'), ('new C().uniquePaths(3,2)', '3'), ('new C().uniquePaths(1,1)', '1'), ('new C().uniquePaths(10,10)', '48620'), ('new C().uniquePaths(23,12)', '193536720')])

m, n = 3, 5; dp = [[None] * n for _ in range(m)]; S = Steps()
S.add('dp[r][c] = number of paths reaching that cell. You can only arrive from above or from the left.', table(dp))
for r in range(m):
    for c in range(n):
        if r == 0 or c == 0: dp[r][c] = 1
        else: dp[r][c] = dp[r - 1][c] + dp[r][c - 1]
    if r == 0: S.add('First row: only one way to get anywhere (keep going right).', table(dp))
    else:
        S.add(f'Row {r}: each cell = above + left.' + (' First column is 1 (keep going down).' if r == 1 else ''), table(dp, (r, n - 1), [(r - 1, n - 1), (r, n - 2)]))
S.add(f'Bottom-right: {dp[m - 1][n - 1]} paths. (Formula: C(6, 2) = 15.)', table(dp, found=(m - 1, n - 1)))
save('unique-paths', 'm = 3, n = 5', S, approach='2-D table')

# ---------------------------------------------------------------- Longest Common Subsequence
P('longest-common-subsequence', ['dynamic-programming', 'string'],
  """Given two strings, return the length of their longest common subsequence (characters in the same order in both, not necessarily adjacent). Return 0 if there is none.""",
  [('text1 = "abcde", text2 = "ace"', '3 ("ace")'), ('text1 = "abc", text2 = "def"', '0')],
  ['1 ≤ lengths ≤ 1000', 'Lowercase letters'],
  ['2-D string DP'], 'Compare the first characters. If equal, they are both in the LCS: 1 + lcs(rest, rest). If not, drop one of them: max(lcs(skip a), lcs(skip b)).',
  [
    A('Plain recursion', 'f(i, j) over suffixes as described.', 'O(2^(m+n))', 'O(m + n)', '''
      f(i, j): if i == m or j == n: return 0
        if a[i] == b[j]: return 1 + f(i+1, j+1)
        return max(f(i+1, j), f(i, j+1))''', '''
      public int longestCommonSubsequence(String text1, String text2) {
          return f(text1, text2, 0, 0);
      }

      private int f(String a, String b, int i, int j) {
          if (i == a.length() || j == b.length()) return 0;
          if (a.charAt(i) == b.charAt(j)) return 1 + f(a, b, i + 1, j + 1);
          return Math.max(f(a, b, i + 1, j), f(a, b, i, j + 1));
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, j).', 'O(m·n)', 'O(m·n)', '''
      same recursion with memo[i][j]''', '''
      private int[][] memo;

      public int longestCommonSubsequence(String text1, String text2) {
          memo = new int[text1.length()][text2.length()];
          for (int[] row : memo) Arrays.fill(row, -1);
          return f(text1, text2, 0, 0);
      }

      private int f(String a, String b, int i, int j) {
          if (i == a.length() || j == b.length()) return 0;
          if (memo[i][j] != -1) return memo[i][j];
          if (a.charAt(i) == b.charAt(j)) return memo[i][j] = 1 + f(a, b, i + 1, j + 1);
          return memo[i][j] = Math.max(f(a, b, i + 1, j), f(a, b, i, j + 1));
      }''', source=S_),
    A('2-D table', 'dp[i][j] = LCS of the first i chars of a and first j of b. Match → diagonal + 1, else max(up, left).', 'O(m·n)', 'O(m·n)', '''
      dp[(m+1) x (n+1)] = 0
      for i in 1..m, j in 1..n:
        dp[i][j] = a[i-1] == b[j-1] ? dp[i-1][j-1] + 1 : max(dp[i-1][j], dp[i][j-1])
      return dp[m][n]''', '''
      public int longestCommonSubsequence(String text1, String text2) {
          int m = text1.length(), n = text2.length();
          int[][] dp = new int[m + 1][n + 1];
          for (int i = 1; i <= m; i++)
              for (int j = 1; j <= n; j++)
                  dp[i][j] = text1.charAt(i - 1) == text2.charAt(j - 1)
                          ? dp[i - 1][j - 1] + 1
                          : Math.max(dp[i - 1][j], dp[i][j - 1]);
          return dp[m][n];
      }''', source=S_),
    A('Two rows', 'Row i only needs row i − 1: keep prev and cur.', 'O(m·n)', 'O(min(m, n))', '''
      prev = [0] * (n+1)
      for i in 1..m:
        cur = [0] * (n+1)
        for j in 1..n: cur[j] = match ? prev[j-1] + 1 : max(prev[j], cur[j-1])
        prev = cur
      return prev[n]''', '''
      public int longestCommonSubsequence(String text1, String text2) {
          if (text2.length() > text1.length()) return longestCommonSubsequence(text2, text1);
          int n = text2.length();
          int[] prev = new int[n + 1];
          for (int i = 1; i <= text1.length(); i++) {
              int[] cur = new int[n + 1];
              for (int j = 1; j <= n; j++)
                  cur[j] = text1.charAt(i - 1) == text2.charAt(j - 1) ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
              prev = cur;
          }
          return prev[n];
      }''', source=S_, optimal=True),
  ],
  ['A padding row and column of zeros (size m + 1 × n + 1) removes all edge checks.'])
T('longest-common-subsequence', [('new C().longestCommonSubsequence("abcde","ace")', '3'), ('new C().longestCommonSubsequence("abc","abc")', '3'), ('new C().longestCommonSubsequence("abc","def")', '0'), ('new C().longestCommonSubsequence("bsbininm","jmjkbkjkv")', '1')])

a, b = 'abcde', 'ace'
dp = [[0] * 4] + [[0] + [None] * 3 for _ in range(5)]
S = Steps()
S.add('Rows = prefixes of "abcde", columns = prefixes of "ace". Row 0 and column 0 are empty prefixes (0).', table(dp, label='dp (rows: ·abcde, cols: ·ace)'))
for i in range(1, 6):
    for j in range(1, 4):
        if a[i - 1] == b[j - 1]:
            dp[i][j] = dp[i - 1][j - 1] + 1
            S.add(f'"{a[i - 1]}" == "{b[j - 1]}": diagonal + 1 = {dp[i][j]}.', table(dp, (i, j), [(i - 1, j - 1)], label='dp (rows: ·abcde, cols: ·ace)'))
        else:
            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    if a[i - 1] not in b:
        S.add(f'Row "{a[i - 1]}": no match in "ace", so each cell copies max(up, left).', table(dp, (i, 3), [(i - 1, 3), (i, 2)], label='dp (rows: ·abcde, cols: ·ace)'))
S.add('LCS length = 3 ("ace").', table(dp, found=(5, 3), label='dp (rows: ·abcde, cols: ·ace)'))
save('longest-common-subsequence', 'text1 = "abcde", text2 = "ace"', S, approach='2-D table')

# ---------------------------------------------------------------- Best Time to Buy and Sell Stock with Cooldown
P('best-time-to-buy-and-sell-stock-with-cooldown', ['dynamic-programming', 'state-machine'],
  """Given daily prices, return the maximum profit with as many buy/sell transactions as you like, holding at most one share at a time, and with a one-day cooldown after every sale (no buying the next day).""",
  [('prices = [1,2,3,0,2]', '3 (buy, sell, cooldown, buy, sell)'), ('prices = [1]', '0')],
  ['1 ≤ prices.length ≤ 5000'],
  ['State-machine DP'], 'Each day you are in one of three states: holding a share, just sold (cooling down), or resting (free to buy). Write each state\'s best profit from yesterday\'s states.',
  [
    A('Plain recursion', 'f(i, canBuy): if canBuy, either buy (−price, then f(i + 1, false)) or wait. If holding, either sell (+price, then skip a day: f(i + 2, true)) or wait.', 'O(2ⁿ)', 'O(n)', '''
      f(i, canBuy): if i >= n: return 0
        wait = f(i+1, canBuy)
        if canBuy: return max(wait, -p[i] + f(i+1, false))
        return max(wait, p[i] + f(i+2, true))''', '''
      public int maxProfit(int[] prices) {
          return f(prices, 0, true);
      }

      private int f(int[] p, int i, boolean canBuy) {
          if (i >= p.length) return 0;
          int wait = f(p, i + 1, canBuy);
          if (canBuy) return Math.max(wait, -p[i] + f(p, i + 1, false));
          return Math.max(wait, p[i] + f(p, i + 2, true));
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, canBuy): 2n states.', 'O(n)', 'O(n)', '''
      same recursion with memo[i][canBuy]''', '''
      private Integer[][] memo;

      public int maxProfit(int[] prices) {
          memo = new Integer[prices.length][2];
          return f(prices, 0, 1);
      }

      private int f(int[] p, int i, int canBuy) {
          if (i >= p.length) return 0;
          if (memo[i][canBuy] != null) return memo[i][canBuy];
          int wait = f(p, i + 1, canBuy);
          int act = canBuy == 1 ? -p[i] + f(p, i + 1, 0) : p[i] + f(p, i + 2, 1);
          return memo[i][canBuy] = Math.max(wait, act);
      }''', source=S_),
    A('Three-state machine', 'hold = max(hold, rest − price); sold = hold + price; rest = max(rest, sold). Update all three from yesterday\'s values.', 'O(n)', 'O(1)', '''
      hold = -∞, sold = 0, rest = 0
      for p in prices:
        (hold, sold, rest) = (max(hold, rest - p), hold + p, max(rest, sold))
      return max(sold, rest)''', '''
      public int maxProfit(int[] prices) {
          int hold = Integer.MIN_VALUE / 2, sold = 0, rest = 0;
          for (int p : prices) {
              int prevHold = hold, prevSold = sold;
              hold = Math.max(hold, rest - p);
              sold = prevHold + p;
              rest = Math.max(rest, prevSold);
          }
          return Math.max(sold, rest);
      }''', source=S_, optimal=True),
  ],
  ['Buying uses yesterday\'s "rest", never yesterday\'s "sold": that is the cooldown.', 'Update from saved copies of yesterday\'s values.'])
T('best-time-to-buy-and-sell-stock-with-cooldown', [('new C().maxProfit(a(1,2,3,0,2))', '3'), ('new C().maxProfit(a(1))', '0'), ('new C().maxProfit(a(2,1))', '0'), ('new C().maxProfit(a(1,2,4))', '3'), ('new C().maxProfit(a(6,1,6,4,3,0,2))', '7')])

prices = [1, 2, 3, 0, 2]; hold, sold, rest = float('-inf'), 0, 0; S = Steps()
S.add('Three states: holding a share, just sold (cooldown tomorrow), resting (free to buy).', arr(prices, label='prices'), hold='−∞', sold=0, rest=0)
for i, p in enumerate(prices):
    hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
    S.add(f'Day {i} (price {p}): hold = max(hold, rest − {p}) = {hold}; sold = old hold + {p} = {sold if sold > -1e9 else "−∞"}; rest = {rest}.', arr(prices, {'day': i}, marks={i: 'active'}, label='prices'), hold=hold, sold=sold if sold > -1e9 else '−∞', rest=rest)
S.add(f'Best profit = max(sold, rest) = {max(sold, rest)}.', arr(prices, marks={0: 'good', 1: 'bad', 3: 'good', 4: 'bad'}, label='prices'), answer=max(sold, rest))
save('best-time-to-buy-and-sell-stock-with-cooldown', 'prices = [1,2,3,0,2]', S)

# ---------------------------------------------------------------- Coin Change II
P('coin-change-ii', ['dynamic-programming'],
  """Given coin denominations (unlimited of each) and an amount, return the number of combinations that make the amount. Order does not matter: 1+2 and 2+1 are the same.""",
  [('amount = 5, coins = [1,2,5]', '4'), ('amount = 3, coins = [2]', '0'), ('amount = 10, coins = [10]', '1')],
  ['0 ≤ amount ≤ 5000', 'Coins distinct', 'The answer fits in a 32-bit int'],
  ['Unbounded knapsack (count)'], 'Loop over coins in the OUTER loop: then every combination is built in coin order, so each multiset is counted once.',
  [
    A('Plain recursion', 'f(i, a) = ways using coins[i..] for amount a = f(i, a − coins[i]) (use it again) + f(i + 1, a) (never use it again).', 'O(2^a)', 'O(a)', '''
      f(i, a): if a == 0: return 1; if a < 0 or i == n: return 0
               return f(i, a - coins[i]) + f(i+1, a)''', '''
      public int change(int amount, int[] coins) {
          return f(coins, 0, amount);
      }

      private int f(int[] coins, int i, int a) {
          if (a == 0) return 1;
          if (a < 0 || i == coins.length) return 0;
          return f(coins, i, a - coins[i]) + f(coins, i + 1, a);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, a).', 'O(n · a)', 'O(n · a)', '''
      same recursion with memo[i][a]''', '''
      private Integer[][] memo;

      public int change(int amount, int[] coins) {
          memo = new Integer[coins.length][amount + 1];
          return f(coins, 0, amount);
      }

      private int f(int[] coins, int i, int a) {
          if (a == 0) return 1;
          if (a < 0 || i == coins.length) return 0;
          if (memo[i][a] != null) return memo[i][a];
          return memo[i][a] = f(coins, i, a - coins[i]) + f(coins, i + 1, a);
      }''', source=S_),
    A('2-D table', 'dp[i][a] = ways using the first i coins. dp[i][a] = dp[i − 1][a] + dp[i][a − coin].', 'O(n · a)', 'O(n · a)', '''
      dp[i][0] = 1 for all i
      for i in 1..n, a in 1..amount:
        dp[i][a] = dp[i-1][a] + (a >= c ? dp[i][a-c] : 0)
      return dp[n][amount]''', '''
      public int change(int amount, int[] coins) {
          int n = coins.length;
          int[][] dp = new int[n + 1][amount + 1];
          for (int i = 0; i <= n; i++) dp[i][0] = 1;
          for (int i = 1; i <= n; i++)
              for (int a = 1; a <= amount; a++) {
                  dp[i][a] = dp[i - 1][a];
                  if (a >= coins[i - 1]) dp[i][a] += dp[i][a - coins[i - 1]];
              }
          return dp[n][amount];
      }''', source=S_),
    A('1-D array, coins outer', 'dp[0] = 1. For each coin c, for a from c up: dp[a] += dp[a − c].', 'O(n · a)', 'O(a)', '''
      dp[0] = 1
      for c in coins:
        for a in c..amount: dp[a] += dp[a - c]
      return dp[amount]''', '''
      public int change(int amount, int[] coins) {
          int[] dp = new int[amount + 1];
          dp[0] = 1;
          for (int c : coins)
              for (int a = c; a <= amount; a++) dp[a] += dp[a - c];
          return dp[amount];
      }''', source=S_, optimal=True),
  ],
  ['Swapping the loops (amount outer, coins inner) counts permutations, not combinations.', 'Upward loop over amounts allows reusing a coin (unbounded).'])
T('coin-change-ii', [('new C().change(5,a(1,2,5))', '4'), ('new C().change(3,a(2))', '0'), ('new C().change(10,a(10))', '1'), ('new C().change(0,a(7))', '1')])

coins = [1, 2, 5]; amt = 5; dp = [1] + [0] * amt; S = Steps()
S.add('dp[a] = combinations making a. Add one coin type at a time.', arr(dp, label='dp[0..5]'))
for c in coins:
    for x in range(c, amt + 1): dp[x] += dp[x - c]
    S.add(f'Allow coin {c}: dp[a] += dp[a − {c}] for a ≥ {c}.', arr(dp, marks={x: 'active' for x in range(c, amt + 1)}, label='dp[0..5]'), coin=c)
S.add('4 ways: 5, 2+2+1, 2+1+1+1, 1+1+1+1+1.', arr(dp, marks={5: 'found'}, label='dp[0..5]'))
save('coin-change-ii', 'amount = 5, coins = [1,2,5]', S)

# ---------------------------------------------------------------- Target Sum
P('target-sum', ['dynamic-programming', 'backtracking'],
  """Put a '+' or '-' in front of every number in nums. Return how many sign assignments make the expression equal target.""",
  [('nums = [1,1,1,1,1], target = 3', '5'), ('nums = [1], target = 1', '1')],
  ['1 ≤ nums.length ≤ 20', '0 ≤ nums[i] ≤ 1000', 'sum(nums) ≤ 1000'],
  ['Subset-sum counting'], 'Let P be the numbers with "+". P − (total − P) = target, so P = (total + target) / 2. Count subsets with that sum.',
  [
    A('Plain recursion', 'Try + and − for each number.', 'O(2ⁿ)', 'O(n)', '''
      f(i, sum): if i == n: return sum == target ? 1 : 0
                 return f(i+1, sum + nums[i]) + f(i+1, sum - nums[i])''', '''
      public int findTargetSumWays(int[] nums, int target) {
          return f(nums, 0, 0, target);
      }

      private int f(int[] nums, int i, int sum, int target) {
          if (i == nums.length) return sum == target ? 1 : 0;
          return f(nums, i + 1, sum + nums[i], target) + f(nums, i + 1, sum - nums[i], target);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, sum); offset sum by the total so it can index an array.', 'O(n · total)', 'O(n · total)', '''
      same recursion with memo[i][sum + total]''', '''
      private Integer[][] memo;
      private int total;

      public int findTargetSumWays(int[] nums, int target) {
          for (int x : nums) total += x;
          memo = new Integer[nums.length][2 * total + 1];
          return f(nums, 0, 0, target);
      }

      private int f(int[] nums, int i, int sum, int target) {
          if (i == nums.length) return sum == target ? 1 : 0;
          if (memo[i][sum + total] != null) return memo[i][sum + total];
          return memo[i][sum + total] = f(nums, i + 1, sum + nums[i], target) + f(nums, i + 1, sum - nums[i], target);
      }''', source=S_),
    A('Subset-sum count (1-D)', 'If total + target is odd or |target| > total, 0. Else count subsets summing to P = (total + target) / 2 with a downward 1-D DP.', 'O(n · total)', 'O(total)', '''
      if |target| > total or (total + target) odd: return 0
      P = (total + target) / 2; dp[0] = 1
      for x in nums: for s from P down to x: dp[s] += dp[s - x]
      return dp[P]''', '''
      public int findTargetSumWays(int[] nums, int target) {
          int total = 0;
          for (int x : nums) total += x;
          if (Math.abs(target) > total || (total + target) % 2 != 0) return 0;
          int P = (total + target) / 2;
          int[] dp = new int[P + 1];
          dp[0] = 1;
          for (int x : nums)
              for (int s = P; s >= x; s--) dp[s] += dp[s - x];
          return dp[P];
      }''', source=S_, optimal=True),
  ],
  ['Zeros double the count (+0 and −0 are different assignments); the DP handles this because s ≥ 0 includes x = 0.', 'Check |target| ≤ total before indexing.'])
T('target-sum', [('new C().findTargetSumWays(a(1,1,1,1,1),3)', '5'), ('new C().findTargetSumWays(a(1),1)', '1'), ('new C().findTargetSumWays(a(1),2)', '0'), ('new C().findTargetSumWays(a(0,0,1),1)', '4'), ('new C().findTargetSumWays(a(100),-200)', '0')])

nums = [1, 1, 1, 1, 1]; P_ = 4; dp = [1] + [0] * P_; S = Steps()
S.add('Total 5, target 3 → the "+" numbers must sum to P = (5 + 3) / 2 = 4. Count subsets summing to 4.', arr(nums, label='nums'), arr(dp, marks={0: 'done'}, label='ways to make 0..4'))
for i, x in enumerate(nums):
    for s in range(P_, x - 1, -1): dp[s] += dp[s - x]
    S.add(f'Include number {i} (value {x}) or not.', arr(nums, {'i': i}, marks={i: 'active'}, label='nums'), arr(dp, marks={s: 'done' for s in range(5) if dp[s]}, label='ways to make 0..4'))
S.add('5 ways to pick four 1s to be positive.', arr(nums, label='nums'), arr(dp, marks={4: 'found'}, label='ways to make 0..4'))
save('target-sum', 'nums = [1,1,1,1,1], target = 3', S)

# ---------------------------------------------------------------- Interleaving String
P('interleaving-string', ['dynamic-programming', 'string'],
  """Return true if s3 can be formed by interleaving s1 and s2: using all characters of both, keeping each string's own order.""",
  [('s1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"', 'true'), ('s1 = "aabcc", s2 = "dbbca", s3 = "aadbbbaccc"', 'false'), ('s1 = "", s2 = "", s3 = ""', 'true')],
  ['0 ≤ s1.length, s2.length ≤ 100', 's3.length ≤ 200'],
  ['2-D string DP'], 'dp[i][j] = can the first i of s1 and first j of s2 form the first i + j of s3. The last character came from s1 or from s2.',
  [
    A('Plain recursion', 'f(i, j): take s3[i + j] from s1 if it matches s1[i], or from s2 if it matches s2[j].', 'O(2^(m+n))', 'O(m + n)', '''
      if m + n != len(s3): return false
      f(i, j): if i == m and j == n: return true
        return (i < m and s1[i] == s3[i+j] and f(i+1, j)) or
               (j < n and s2[j] == s3[i+j] and f(i, j+1))''', '''
      public boolean isInterleave(String s1, String s2, String s3) {
          if (s1.length() + s2.length() != s3.length()) return false;
          return f(s1, s2, s3, 0, 0);
      }

      private boolean f(String a, String b, String c, int i, int j) {
          if (i == a.length() && j == b.length()) return true;
          if (i < a.length() && a.charAt(i) == c.charAt(i + j) && f(a, b, c, i + 1, j)) return true;
          return j < b.length() && b.charAt(j) == c.charAt(i + j) && f(a, b, c, i, j + 1);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, j).', 'O(m·n)', 'O(m·n)', '''
      same recursion with memo[i][j]''', '''
      private Boolean[][] memo;

      public boolean isInterleave(String s1, String s2, String s3) {
          if (s1.length() + s2.length() != s3.length()) return false;
          memo = new Boolean[s1.length() + 1][s2.length() + 1];
          return f(s1, s2, s3, 0, 0);
      }

      private boolean f(String a, String b, String c, int i, int j) {
          if (i == a.length() && j == b.length()) return true;
          if (memo[i][j] != null) return memo[i][j];
          boolean ok = (i < a.length() && a.charAt(i) == c.charAt(i + j) && f(a, b, c, i + 1, j))
                    || (j < b.length() && b.charAt(j) == c.charAt(i + j) && f(a, b, c, i, j + 1));
          return memo[i][j] = ok;
      }''', source=S_),
    A('2-D table', 'dp[0][0] = true; dp[i][j] = (dp[i−1][j] and s1[i−1] == s3[i+j−1]) or (dp[i][j−1] and s2[j−1] == s3[i+j−1]).', 'O(m·n)', 'O(m·n)', '''
      dp[0][0] = true
      for i in 0..m, j in 0..n (not both 0):
        dp[i][j] = (i > 0 and dp[i-1][j] and s1[i-1] == s3[i+j-1]) or
                   (j > 0 and dp[i][j-1] and s2[j-1] == s3[i+j-1])''', '''
      public boolean isInterleave(String s1, String s2, String s3) {
          int m = s1.length(), n = s2.length();
          if (m + n != s3.length()) return false;
          boolean[][] dp = new boolean[m + 1][n + 1];
          dp[0][0] = true;
          for (int i = 0; i <= m; i++)
              for (int j = 0; j <= n; j++) {
                  if (i > 0 && dp[i - 1][j] && s1.charAt(i - 1) == s3.charAt(i + j - 1)) dp[i][j] = true;
                  if (j > 0 && dp[i][j - 1] && s2.charAt(j - 1) == s3.charAt(i + j - 1)) dp[i][j] = true;
              }
          return dp[m][n];
      }''', source=S_),
    A('1-D row', 'Row i only depends on row i − 1 and the cell to the left: keep one array.', 'O(m·n)', 'O(n)', '''
      dp[j] for the current i; dp[j] = (dp[j] and s1 match) or (dp[j-1] and s2 match)''', '''
      public boolean isInterleave(String s1, String s2, String s3) {
          int m = s1.length(), n = s2.length();
          if (m + n != s3.length()) return false;
          boolean[] dp = new boolean[n + 1];
          for (int i = 0; i <= m; i++)
              for (int j = 0; j <= n; j++) {
                  if (i == 0 && j == 0) dp[j] = true;
                  else {
                      boolean fromS1 = i > 0 && dp[j] && s1.charAt(i - 1) == s3.charAt(i + j - 1);
                      boolean fromS2 = j > 0 && dp[j - 1] && s2.charAt(j - 1) == s3.charAt(i + j - 1);
                      dp[j] = fromS1 || fromS2;
                  }
              }
          return dp[n];
      }''', source=S_, optimal=True),
  ],
  ['Check lengths first: m + n must equal |s3|.', 'Greedy "take from s1 whenever it matches" fails when both strings match.'])
T('interleaving-string', [('new C().isInterleave("aabcc","dbbca","aadbbcbcac")', 'true'), ('new C().isInterleave("aabcc","dbbca","aadbbbaccc")', 'false'), ('new C().isInterleave("","","")', 'true'), ('new C().isInterleave("a","","c")', 'false'), ('new C().isInterleave("ab","bc","babc")', 'true'), ('new C().isInterleave("ab","bc","bbac")', 'false')])

s1, s2, s3 = 'ab', 'bc', 'babc'
dp = [[None] * 3 for _ in range(3)]; S = Steps()
S.add('dp[i][j]: can s1[:i] and s2[:j] form s3[:i+j]? Rows = s1 "ab", columns = s2 "bc".', table(dp, label='dp (rows ·ab, cols ·bc)'))
for i in range(3):
    for j in range(3):
        if i == 0 and j == 0: dp[i][j] = 'T'; continue
        ok = (i > 0 and dp[i - 1][j] == 'T' and s1[i - 1] == s3[i + j - 1]) or (j > 0 and dp[i][j - 1] == 'T' and s2[j - 1] == s3[i + j - 1])
        dp[i][j] = 'T' if ok else 'F'
    S.add(f'Row {i}: ' + ('using only s2.' if i == 0 else f'using s1[:{i}] = "{s1[:i]}".'), table(dp, (i, 2), label='dp (rows ·ab, cols ·bc)'))
S.add('dp[2][2] is true: "babc" = b (s2) + a (s1) + b (s1) + c (s2).', table(dp, found=(2, 2), label='dp (rows ·ab, cols ·bc)'))
save('interleaving-string', 's1 = "ab", s2 = "bc", s3 = "babc"', S, approach='2-D table')

# ---------------------------------------------------------------- Longest Increasing Path in a Matrix
P('longest-increasing-path-in-a-matrix', ['dynamic-programming', 'dfs', 'topological-sort', 'matrix'],
  """Given an integer matrix, return the length of the longest strictly increasing path, moving up, down, left or right.""",
  [('matrix = [[9,9,4],[6,6,8],[2,1,1]]', '4 ([1,2,6,9])'), ('matrix = [[3,4,5],[3,2,6],[2,2,1]]', '4 ([3,4,5,6])'), ('matrix = [[1]]', '1')],
  ['1 ≤ m, n ≤ 200'],
  ['DFS + memoisation'], 'Strictly increasing paths cannot loop, so the cells form a DAG. longest(cell) = 1 + max longest(bigger neighbour), and it never changes: cache it.',
  [
    A('Plain DFS from every cell', 'From each cell, try all increasing neighbours recursively.', 'O(4^(m·n)) worst case', 'O(m·n)', '''
      dfs(r, c): best = 1
        for neighbour with larger value: best = max(best, 1 + dfs(nb))
        return best
      return max over cells''', '''
      public int longestIncreasingPath(int[][] matrix) {
          int best = 0;
          for (int r = 0; r < matrix.length; r++)
              for (int c = 0; c < matrix[0].length; c++)
                  best = Math.max(best, dfs(matrix, r, c));
          return best;
      }

      private int dfs(int[][] g, int r, int c) {
          int best = 1;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int[] d : dirs) {
              int nr = r + d[0], nc = c + d[1];
              if (nr >= 0 && nc >= 0 && nr < g.length && nc < g[0].length && g[nr][nc] > g[r][c])
                  best = Math.max(best, 1 + dfs(g, nr, nc));
          }
          return best;
      }''', source=S_),
    A('Topological sort (peel by layers)', 'out-degree = number of bigger neighbours. Repeatedly remove cells with out-degree 0 (local peaks) layer by layer; the number of layers is the answer.', 'O(m·n)', 'O(m·n)', '''
      queue = cells with no bigger neighbour; layers = 0
      while queue:
        layers += 1
        for each cell in this layer:
          for smaller neighbour: outdeg -= 1; if 0: push
      return layers''', '''
      public int longestIncreasingPath(int[][] matrix) {
          int m = matrix.length, n = matrix[0].length;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          int[][] out = new int[m][n];
          Deque<int[]> q = new ArrayDeque<>();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++) {
                  for (int[] d : dirs) {
                      int nr = r + d[0], nc = c + d[1];
                      if (nr >= 0 && nc >= 0 && nr < m && nc < n && matrix[nr][nc] > matrix[r][c]) out[r][c]++;
                  }
                  if (out[r][c] == 0) q.add(new int[]{r, c});
              }
          int layers = 0;
          while (!q.isEmpty()) {
              layers++;
              for (int size = q.size(); size > 0; size--) {
                  int[] cur = q.poll();
                  for (int[] d : dirs) {
                      int nr = cur[0] + d[0], nc = cur[1] + d[1];
                      if (nr >= 0 && nc >= 0 && nr < m && nc < n && matrix[nr][nc] < matrix[cur[0]][cur[1]] && --out[nr][nc] == 0)
                          q.add(new int[]{nr, nc});
                  }
              }
          }
          return layers;
      }''', source=S_),
    A('DFS with memo', 'memo[r][c] = longest path starting at (r, c). Compute once; every cell and edge is processed once.', 'O(m·n)', 'O(m·n)', '''
      dfs(r, c): if memo[r][c]: return it
        best = 1
        for larger neighbour: best = max(best, 1 + dfs(nb))
        memo[r][c] = best; return best
      return max over cells''', '''
      private int[][] memo;

      public int longestIncreasingPath(int[][] matrix) {
          memo = new int[matrix.length][matrix[0].length];
          int best = 0;
          for (int r = 0; r < matrix.length; r++)
              for (int c = 0; c < matrix[0].length; c++)
                  best = Math.max(best, dfs(matrix, r, c));
          return best;
      }

      private int dfs(int[][] g, int r, int c) {
          if (memo[r][c] != 0) return memo[r][c];
          int best = 1;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int[] d : dirs) {
              int nr = r + d[0], nc = c + d[1];
              if (nr >= 0 && nc >= 0 && nr < g.length && nc < g[0].length && g[nr][nc] > g[r][c])
                  best = Math.max(best, 1 + dfs(g, nr, nc));
          }
          return memo[r][c] = best;
      }''', source=S_, optimal=True),
  ],
  ['No visited set is needed: strictly increasing paths can never revisit a cell.'])
T('longest-increasing-path-in-a-matrix', [('new C().longestIncreasingPath(new int[][]{{9,9,4},{6,6,8},{2,1,1}})', '4'), ('new C().longestIncreasingPath(new int[][]{{3,4,5},{3,2,6},{2,2,1}})', '4'), ('new C().longestIncreasingPath(new int[][]{{1}})', '1'), ('new C().longestIncreasingPath(new int[][]{{1,2,3},{6,5,4},{7,8,9}})', '9')])

M = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]; memo = [[None] * 3 for _ in range(3)]; S = Steps()
S.add('memo[r][c] = longest increasing path starting at that cell. Compute each cell once.', grid(M, label='matrix'), table(memo, label='memo'))
def dfs(r, c):
    if memo[r][c]: return memo[r][c]
    best = 1
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        a, b = r + dr, c + dc
        if 0 <= a < 3 and 0 <= b < 3 and M[a][b] > M[r][c]: best = max(best, 1 + dfs(a, b))
    memo[r][c] = best
    S.add(f'Cell ({r},{c}) = {M[r][c]}: longest path from here = {best}.', grid(M, {(r, c): 'active'}, label='matrix'), table(memo, (r, c), label='memo'))
    return best
for r in range(3):
    for c in range(3): dfs(r, c)
S.add('Max over memo = 4: 1 → 2 → 6 → 9.', grid(M, {(2, 1): 'found', (2, 0): 'found', (1, 0): 'found', (0, 0): 'found'}, label='matrix'), table(memo, found=(2, 1), label='memo'))
save('longest-increasing-path-in-a-matrix', 'matrix = [[9,9,4],[6,6,8],[2,1,1]]', S)

# ---------------------------------------------------------------- Distinct Subsequences
P('distinct-subsequences', ['dynamic-programming', 'string'],
  """Given strings s and t, return how many distinct subsequences of s equal t (choosing different positions counts as different).""",
  [('s = "rabbbit", t = "rabbit"', '3'), ('s = "babgbag", t = "bag"', '5')],
  ['1 ≤ s.length, t.length ≤ 1000', 'The answer fits in a 32-bit int'],
  ['2-D string DP'], 'At s[i]: you can always skip it. If it equals t[j], you can also use it to match t[j]. ways(i, j) = ways(i+1, j) + (match ? ways(i+1, j+1) : 0).',
  [
    A('Plain recursion', 'f(i, j) as above; f(_, m) = 1 (all of t matched), f(n, j < m) = 0.', 'O(2ⁿ)', 'O(n)', '''
      f(i, j): if j == m: return 1; if i == n: return 0
        res = f(i+1, j)
        if s[i] == t[j]: res += f(i+1, j+1)
        return res''', '''
      public int numDistinct(String s, String t) {
          return f(s, t, 0, 0);
      }

      private int f(String s, String t, int i, int j) {
          if (j == t.length()) return 1;
          if (i == s.length()) return 0;
          int res = f(s, t, i + 1, j);
          if (s.charAt(i) == t.charAt(j)) res += f(s, t, i + 1, j + 1);
          return res;
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, j).', 'O(n·m)', 'O(n·m)', '''
      same recursion with memo[i][j]''', '''
      private Integer[][] memo;

      public int numDistinct(String s, String t) {
          memo = new Integer[s.length()][t.length()];
          return f(s, t, 0, 0);
      }

      private int f(String s, String t, int i, int j) {
          if (j == t.length()) return 1;
          if (i == s.length()) return 0;
          if (memo[i][j] != null) return memo[i][j];
          int res = f(s, t, i + 1, j);
          if (s.charAt(i) == t.charAt(j)) res += f(s, t, i + 1, j + 1);
          return memo[i][j] = res;
      }''', source=S_),
    A('2-D table', 'dp[i][j] = ways for prefixes s[:i] and t[:j]. dp[i][0] = 1. dp[i][j] = dp[i−1][j] + (s[i−1] == t[j−1] ? dp[i−1][j−1] : 0).', 'O(n·m)', 'O(n·m)', '''
      dp[i][0] = 1
      for i in 1..n, j in 1..m:
        dp[i][j] = dp[i-1][j] + (s[i-1] == t[j-1] ? dp[i-1][j-1] : 0)
      return dp[n][m]''', '''
      public int numDistinct(String s, String t) {
          int n = s.length(), m = t.length();
          int[][] dp = new int[n + 1][m + 1];
          for (int i = 0; i <= n; i++) dp[i][0] = 1;
          for (int i = 1; i <= n; i++)
              for (int j = 1; j <= m; j++) {
                  dp[i][j] = dp[i - 1][j];
                  if (s.charAt(i - 1) == t.charAt(j - 1)) dp[i][j] += dp[i - 1][j - 1];
              }
          return dp[n][m];
      }''', source=S_),
    A('1-D array', 'Keep dp[j] over t; for each character of s, update j from m DOWN to 1 so dp[j − 1] is still the previous row.', 'O(n·m)', 'O(m)', '''
      dp[0] = 1
      for ch in s:
        for j from m down to 1: if ch == t[j-1]: dp[j] += dp[j-1]
      return dp[m]''', '''
      public int numDistinct(String s, String t) {
          int m = t.length();
          int[] dp = new int[m + 1];
          dp[0] = 1;
          for (int i = 0; i < s.length(); i++)
              for (int j = m; j >= 1; j--)
                  if (s.charAt(i) == t.charAt(j - 1)) dp[j] += dp[j - 1];
          return dp[m];
      }''', source=S_, optimal=True),
  ],
  ['Empty t matches every prefix of s exactly once (dp[i][0] = 1).', 'In the 1-D version, iterate j downward.'])
T('distinct-subsequences', [('new C().numDistinct("rabbbit","rabbit")', '3'), ('new C().numDistinct("babgbag","bag")', '5'), ('new C().numDistinct("abc","abcd")', '0'), ('new C().numDistinct("aaa","a")', '3')])

s, t = 'babgbag', 'bag'; dp = [1, 0, 0, 0]; S = Steps()
S.add('dp[j] = ways to form t[:j] so far ("", "b", "ba", "bag"). Read s left to right.', arr(list(s), label='s'), arr(dp, label='dp over "·bag"'))
for i, ch in enumerate(s):
    hit = []
    for j in range(3, 0, -1):
        if ch == t[j - 1]: dp[j] += dp[j - 1]; hit.append(j)
    S.add(f'"{ch}"' + (f' extends t[:{hit[0] - 1}] → t[:{hit[0]}]: dp[{hit[0]}] += dp[{hit[0] - 1}].' if hit else ' matches nothing in "bag".'), arr(list(s), {'i': i}, marks={i: 'active'}, label='s'), arr(dp, marks={j: 'active' for j in hit}, label='dp over "·bag"'))
S.add(f'{dp[3]} distinct ways to pick "bag".', arr(list(s), label='s'), arr(dp, marks={3: 'found'}, label='dp over "·bag"'))
save('distinct-subsequences', 's = "babgbag", t = "bag"', S)

# ---------------------------------------------------------------- Edit Distance
P('edit-distance', ['dynamic-programming', 'string'],
  """Return the minimum number of operations (insert a character, delete a character, replace a character) to turn word1 into word2.""",
  [('word1 = "horse", word2 = "ros"', '3'), ('word1 = "intention", word2 = "execution"', '5')],
  ['0 ≤ lengths ≤ 500'],
  ['2-D string DP'], 'Compare the current characters. Equal: no cost, move both. Different: 1 + the cheapest of insert (j + 1), delete (i + 1) or replace (both + 1).',
  [
    A('Plain recursion', 'f(i, j) = edits to turn word1[i:] into word2[j:].', 'O(3^(m+n))', 'O(m + n)', '''
      f(i, j): if i == m: return n - j; if j == n: return m - i
        if a[i] == b[j]: return f(i+1, j+1)
        return 1 + min(f(i, j+1), f(i+1, j), f(i+1, j+1))''', '''
      public int minDistance(String word1, String word2) {
          return f(word1, word2, 0, 0);
      }

      private int f(String a, String b, int i, int j) {
          if (i == a.length()) return b.length() - j;
          if (j == b.length()) return a.length() - i;
          if (a.charAt(i) == b.charAt(j)) return f(a, b, i + 1, j + 1);
          return 1 + Math.min(f(a, b, i, j + 1), Math.min(f(a, b, i + 1, j), f(a, b, i + 1, j + 1)));
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, j).', 'O(m·n)', 'O(m·n)', '''
      same recursion with memo[i][j]''', '''
      private int[][] memo;

      public int minDistance(String word1, String word2) {
          memo = new int[word1.length()][word2.length()];
          for (int[] row : memo) Arrays.fill(row, -1);
          return f(word1, word2, 0, 0);
      }

      private int f(String a, String b, int i, int j) {
          if (i == a.length()) return b.length() - j;
          if (j == b.length()) return a.length() - i;
          if (memo[i][j] != -1) return memo[i][j];
          if (a.charAt(i) == b.charAt(j)) return memo[i][j] = f(a, b, i + 1, j + 1);
          return memo[i][j] = 1 + Math.min(f(a, b, i, j + 1), Math.min(f(a, b, i + 1, j), f(a, b, i + 1, j + 1)));
      }''', source=S_),
    A('2-D table', 'dp[i][j] = edits between prefixes a[:i] and b[:j]. dp[i][0] = i, dp[0][j] = j.', 'O(m·n)', 'O(m·n)', '''
      dp[i][0] = i; dp[0][j] = j
      for i, j >= 1:
        dp[i][j] = a[i-1] == b[j-1] ? dp[i-1][j-1]
                 : 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])''', '''
      public int minDistance(String word1, String word2) {
          int m = word1.length(), n = word2.length();
          int[][] dp = new int[m + 1][n + 1];
          for (int i = 0; i <= m; i++) dp[i][0] = i;
          for (int j = 0; j <= n; j++) dp[0][j] = j;
          for (int i = 1; i <= m; i++)
              for (int j = 1; j <= n; j++)
                  dp[i][j] = word1.charAt(i - 1) == word2.charAt(j - 1)
                          ? dp[i - 1][j - 1]
                          : 1 + Math.min(dp[i - 1][j - 1], Math.min(dp[i - 1][j], dp[i][j - 1]));
          return dp[m][n];
      }''', source=S_),
    A('Two rows', 'Keep only the previous row and the current row.', 'O(m·n)', 'O(n)', '''
      prev = [0..n]
      for i in 1..m:
        cur[0] = i
        for j in 1..n: cur[j] = match ? prev[j-1] : 1 + min(prev[j], cur[j-1], prev[j-1])
        prev = cur
      return prev[n]''', '''
      public int minDistance(String word1, String word2) {
          int m = word1.length(), n = word2.length();
          int[] prev = new int[n + 1];
          for (int j = 0; j <= n; j++) prev[j] = j;
          for (int i = 1; i <= m; i++) {
              int[] cur = new int[n + 1];
              cur[0] = i;
              for (int j = 1; j <= n; j++)
                  cur[j] = word1.charAt(i - 1) == word2.charAt(j - 1)
                          ? prev[j - 1]
                          : 1 + Math.min(prev[j - 1], Math.min(prev[j], cur[j - 1]));
              prev = cur;
          }
          return prev[n];
      }''', source=S_, optimal=True),
  ],
  ['Up = delete, left = insert, diagonal = replace (or free match).', 'Base row/column: turning a prefix into "" costs its length.'])
T('edit-distance', [('new C().minDistance("horse","ros")', '3'), ('new C().minDistance("intention","execution")', '5'), ('new C().minDistance("","abc")', '3'), ('new C().minDistance("abc","abc")', '0')])

a, b = 'horse', 'ros'
dp = [[j for j in range(4)]] + [[i] + [None] * 3 for i in range(1, 6)]; S = Steps()
S.add('dp[i][j] = edits to turn "horse"[:i] into "ros"[:j]. Row 0 / column 0 = all inserts / all deletes.', table(dp, label='dp (rows ·horse, cols ·ros)'))
for i in range(1, 6):
    for j in range(1, 4):
        dp[i][j] = dp[i - 1][j - 1] if a[i - 1] == b[j - 1] else 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    S.add(f'Row "{a[i - 1]}": ' + ('matches give a free diagonal step; others take 1 + min(up, left, diagonal).' if any(a[i - 1] == c for c in b) else 'no matches, each cell = 1 + min(up, left, diagonal).'), table(dp, (i, 3), [(i - 1, 3), (i, 2), (i - 1, 2)], label='dp (rows ·horse, cols ·ros)'))
S.add('3 edits: horse → rorse (replace) → rose (delete r) → ros (delete e).', table(dp, found=(5, 3), label='dp (rows ·horse, cols ·ros)'))
save('edit-distance', 'word1 = "horse", word2 = "ros"', S, approach='2-D table')

# ---------------------------------------------------------------- Burst Balloons
P('burst-balloons', ['dynamic-programming', 'interval-dp'],
  """Balloons have values nums[i]. Bursting balloon i earns nums[left] × nums[i] × nums[right], where left and right are its current neighbours (treat outside as 1). Return the maximum coins from bursting all balloons.""",
  [('nums = [3,1,5,8]', '167'), ('nums = [1,5]', '10')],
  ['1 ≤ nums.length ≤ 300', '0 ≤ nums[i] ≤ 100'],
  ['Interval DP (last to burst)'], 'Think about the LAST balloon k to burst in the open interval (l, r). When it bursts, its neighbours are exactly l and r, and the two sides are independent: dp[l][r] = max over k of dp[l][k] + val[l]·val[k]·val[r] + dp[k][r].',
  [
    A('Try every burst order', 'Recursively burst each remaining balloon first, removing it from the list.', 'O(n!)', 'O(n²)', '''
      f(list): if empty: return 0
        for i in list: coins = left·list[i]·right + f(list without i)
        return max''', '''
      public int maxCoins(int[] nums) {
          List<Integer> list = new ArrayList<>();
          for (int x : nums) list.add(x);
          return f(list);
      }

      private int f(List<Integer> list) {
          if (list.isEmpty()) return 0;
          int best = 0;
          for (int i = 0; i < list.size(); i++) {
              int left = i > 0 ? list.get(i - 1) : 1, right = i + 1 < list.size() ? list.get(i + 1) : 1;
              int x = list.remove(i);
              best = Math.max(best, left * x * right + f(list));
              list.add(i, x);
          }
          return best;
      }''', source=S_),
    A('Memoised interval recursion', 'Pad with 1 on both ends. f(l, r) = best for balloons strictly between l and r = max over k of f(l, k) + v[l]·v[k]·v[r] + f(k, r).', 'O(n³)', 'O(n²)', '''
      v = [1] + nums + [1]
      f(l, r): if l + 1 == r: return 0
        return max over k in (l, r) of f(l, k) + v[l]*v[k]*v[r] + f(k, r)
      return f(0, n+1)''', '''
      private int[][] memo;
      private int[] v;

      public int maxCoins(int[] nums) {
          int n = nums.length;
          v = new int[n + 2];
          v[0] = v[n + 1] = 1;
          for (int i = 0; i < n; i++) v[i + 1] = nums[i];
          memo = new int[n + 2][n + 2];
          for (int[] row : memo) Arrays.fill(row, -1);
          return f(0, n + 1);
      }

      private int f(int l, int r) {
          if (l + 1 == r) return 0;
          if (memo[l][r] != -1) return memo[l][r];
          int best = 0;
          for (int k = l + 1; k < r; k++) best = Math.max(best, f(l, k) + v[l] * v[k] * v[r] + f(k, r));
          return memo[l][r] = best;
      }''', source=S_),
    A('Bottom-up interval DP', 'Fill dp[l][r] by increasing interval length, so the smaller intervals are ready.', 'O(n³)', 'O(n²)', '''
      v = [1] + nums + [1]
      for len in 2..n+1:
        for l in 0..n+1-len: r = l + len
          dp[l][r] = max over k in (l, r) of dp[l][k] + v[l]*v[k]*v[r] + dp[k][r]
      return dp[0][n+1]''', '''
      public int maxCoins(int[] nums) {
          int n = nums.length;
          int[] v = new int[n + 2];
          v[0] = v[n + 1] = 1;
          for (int i = 0; i < n; i++) v[i + 1] = nums[i];
          int[][] dp = new int[n + 2][n + 2];
          for (int len = 2; len <= n + 1; len++)
              for (int l = 0; l + len <= n + 1; l++) {
                  int r = l + len;
                  for (int k = l + 1; k < r; k++)
                      dp[l][r] = Math.max(dp[l][r], dp[l][k] + v[l] * v[k] * v[r] + dp[k][r]);
              }
          return dp[0][n + 1];
      }''', source=S_, optimal=True),
  ],
  ['Choosing the FIRST balloon to burst does not split the problem (neighbours change); choosing the LAST one does.', 'Intervals are open: l and r themselves are not burst.'])
T('burst-balloons', [('new C().maxCoins(a(3,1,5,8))', '167'), ('new C().maxCoins(a(1,5))', '10'), ('new C().maxCoins(a(7))', '7'), ('new C().maxCoins(a(9,76,64,21,97,60))', '1086136')])

v = [1, 3, 1, 5, 8, 1]; n2 = 6; dp = [[None] * n2 for _ in range(n2)]
for l in range(n2 - 1): dp[l][l + 1] = 0
S = Steps()
S.add('Pad with 1s: [1,3,1,5,8,1]. dp[l][r] = best coins bursting everything strictly between l and r.', arr(v, label='values'), table([[('' if c <= r_ else ('·' if dp[r_][c] is None else dp[r_][c])) for c in range(n2)] for r_ in range(n2)], label='dp[l][r]'))
for ln in range(2, n2):
    for l in range(0, n2 - ln):
        r = l + ln; best = 0; bk = None
        for k in range(l + 1, r):
            c = dp[l][k] + v[l] * v[k] * v[r] + dp[k][r]
            if c > best: best, bk = c, k
        dp[l][r] = best
    show = [[('' if c <= r_ else ('·' if dp[r_][c] is None else dp[r_][c])) for c in range(n2)] for r_ in range(n2)]
    S.add(f'Intervals of length {ln}: try each balloon as the last one burst inside.', arr(v, label='values'), grid(show, {(l, l + ln): 'active' for l in range(n2 - ln)}, label='dp[l][r]'))
S.add(f'dp[0][5] = {dp[0][5]}: burst 1, then 5, then 3, then 8.', arr(v, label='values'), grid([[('' if c <= r_ else dp[r_][c]) for c in range(n2)] for r_ in range(n2)], {(0, 5): 'found'}, label='dp[l][r]'))
save('burst-balloons', 'nums = [3,1,5,8]', S)

# ---------------------------------------------------------------- Regular Expression Matching
P('regular-expression-matching', ['dynamic-programming', 'string', 'recursion'],
  """Implement regex matching with '.' (any single character) and '*' (zero or more of the preceding element). The pattern must match the WHOLE string.""",
  [('s = "aa", p = "a"', 'false'), ('s = "aa", p = "a*"', 'true'), ('s = "ab", p = ".*"', 'true')],
  ['1 ≤ s.length ≤ 20', '1 ≤ p.length ≤ 20', 'Every "*" follows a valid character'],
  ['2-D DP over (i, j)'], 'Look at whether p[j + 1] is "*". If so: skip "x*" entirely (j + 2), or, if s[i] matches x, consume one s character and stay on the star (i + 1, j). Otherwise match one character.',
  [
    A('Plain recursion', 'f(i, j) = does s[i:] match p[j:].', 'O(2^(m+n))', 'O(m + n)', '''
      f(i, j): if j == len(p): return i == len(s)
        first = i < len(s) and p[j] in {s[i], '.'}
        if j + 1 < len(p) and p[j+1] == '*':
          return f(i, j+2) or (first and f(i+1, j))
        return first and f(i+1, j+1)''', '''
      public boolean isMatch(String s, String p) {
          return f(s, p, 0, 0);
      }

      private boolean f(String s, String p, int i, int j) {
          if (j == p.length()) return i == s.length();
          boolean first = i < s.length() && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
          if (j + 1 < p.length() && p.charAt(j + 1) == '*')
              return f(s, p, i, j + 2) || (first && f(s, p, i + 1, j));
          return first && f(s, p, i + 1, j + 1);
      }''', source=S_),
    A('Memoised recursion', 'Cache f(i, j).', 'O(m·n)', 'O(m·n)', '''
      same recursion with memo[i][j]''', '''
      private Boolean[][] memo;

      public boolean isMatch(String s, String p) {
          memo = new Boolean[s.length() + 1][p.length() + 1];
          return f(s, p, 0, 0);
      }

      private boolean f(String s, String p, int i, int j) {
          if (j == p.length()) return i == s.length();
          if (memo[i][j] != null) return memo[i][j];
          boolean first = i < s.length() && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
          boolean ok;
          if (j + 1 < p.length() && p.charAt(j + 1) == '*') ok = f(s, p, i, j + 2) || (first && f(s, p, i + 1, j));
          else ok = first && f(s, p, i + 1, j + 1);
          return memo[i][j] = ok;
      }''', source=S_),
    A('Bottom-up table', 'dp[i][j] = s[i:] matches p[j:]. dp[m][n] = true; fill i from m down, j from n − 1 down using the same rules.', 'O(m·n)', 'O(m·n)', '''
      dp[m][n] = true
      for i from m down to 0, j from n-1 down to 0:
        first = i < m and p[j] in {s[i], '.'}
        if j+1 < n and p[j+1] == '*': dp[i][j] = dp[i][j+2] or (first and dp[i+1][j])
        else: dp[i][j] = first and dp[i+1][j+1]
      return dp[0][0]''', '''
      public boolean isMatch(String s, String p) {
          int m = s.length(), n = p.length();
          boolean[][] dp = new boolean[m + 1][n + 1];
          dp[m][n] = true;
          for (int i = m; i >= 0; i--)
              for (int j = n - 1; j >= 0; j--) {
                  boolean first = i < m && (p.charAt(j) == s.charAt(i) || p.charAt(j) == '.');
                  if (j + 1 < n && p.charAt(j + 1) == '*') dp[i][j] = dp[i][j + 2] || (first && dp[i + 1][j]);
                  else dp[i][j] = first && dp[i + 1][j + 1];
              }
          return dp[0][0];
      }''', source=S_, optimal=True),
  ],
  ['"x*" can match zero characters, so a pattern can match an empty string ("a*b*" matches "").', 'i runs all the way to m (empty remaining string) in the table.'])
T('regular-expression-matching', [('new C().isMatch("aa","a")', 'false'), ('new C().isMatch("aa","a*")', 'true'), ('new C().isMatch("ab",".*")', 'true'), ('new C().isMatch("aab","c*a*b")', 'true'), ('new C().isMatch("mississippi","mis*is*p*.")', 'false'), ('new C().isMatch("ab",".*c")', 'false')])

s, p = 'aab', 'c*a*b'; m, n = 3, 5
dp = [[None] * 6 for _ in range(4)]; dp[3][5] = 'T'
for i in range(3): dp[i][5] = 'F'
S = Steps()
S.add('dp[i][j]: does s[i:] match p[j:]? Bottom-right (both empty) is true; a non-empty string vs empty pattern is false.', table(dp, label='dp (rows s=aab·, cols p=c*a*b·)'))
for i in range(m, -1, -1):
    for j in range(n - 1, -1, -1):
        first = i < m and p[j] in (s[i], '.')
        if j + 1 < n and p[j + 1] == '*': ok = dp[i][j + 2] == 'T' or (first and dp[i + 1][j] == 'T')
        else: ok = first and dp[i + 1][j + 1] == 'T'
        dp[i][j] = 'T' if ok else 'F'
    S.add(f'Row i = {i} (s[i:] = "{s[i:]}"): "x*" cells can skip (j + 2) or eat one char (i + 1).', table(dp, (i, 0), label='dp (rows s=aab·, cols p=c*a*b·)'))
S.add('dp[0][0] is true: c* matches nothing, a* matches "aa", b matches "b".', table(dp, found=(0, 0), label='dp (rows s=aab·, cols p=c*a*b·)'))
save('regular-expression-matching', 's = "aab", p = "c*a*b"', S)
