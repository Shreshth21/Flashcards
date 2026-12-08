import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, grid, save

S_ = 'added'

# ---------------------------------------------------------------- Subsets
P('subsets', ['backtracking', 'bit-mask'],
  """Given an array of unique integers, return all possible subsets (the power set). The result must not contain duplicate subsets; any order is fine.""",
  [('nums = [1,2,3]', '[[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]]'), ('nums = [0]', '[[],[0]]')],
  ['1 ≤ nums.length ≤ 10', 'All values unique'],
  ['Backtracking (include / exclude)'], 'Every element is either in or out: 2ⁿ subsets. Walk the elements in order and branch on that choice; each leaf is one subset.',
  [
    A('Bitmask', 'Count from 0 to 2ⁿ − 1; bit i of the counter says whether nums[i] is in the subset.', 'O(n · 2ⁿ)', 'O(n) besides output', '''
      for mask in 0 .. 2^n - 1:
        subset = [nums[i] for i where bit i of mask is 1]
        res.add(subset)''', '''
      public List<List<Integer>> subsets(int[] nums) {
          List<List<Integer>> res = new ArrayList<>();
          int n = nums.length;
          for (int mask = 0; mask < (1 << n); mask++) {
              List<Integer> sub = new ArrayList<>();
              for (int i = 0; i < n; i++) if ((mask >> i & 1) == 1) sub.add(nums[i]);
              res.add(sub);
          }
          return res;
      }''', source=S_),
    A('Cascading', 'Start with [[]]. For each number, copy every existing subset and append the number to the copy.', 'O(n · 2ⁿ)', 'O(n · 2ⁿ) output', '''
      res = [[]]
      for x in nums:
        for each s in res (snapshot): res.add(s + [x])''', '''
      public List<List<Integer>> subsets(int[] nums) {
          List<List<Integer>> res = new ArrayList<>();
          res.add(new ArrayList<>());
          for (int x : nums) {
              int size = res.size();
              for (int i = 0; i < size; i++) {
                  List<Integer> next = new ArrayList<>(res.get(i));
                  next.add(x);
                  res.add(next);
              }
          }
          return res;
      }''', source=S_),
    A('Backtracking', 'dfs(i): if i == n, record a copy of the current subset. Otherwise include nums[i] and recurse, then remove it (backtrack) and recurse without it.', 'O(n · 2ⁿ)', 'O(n) recursion', '''
      dfs(i):
        if i == n: res.add(copy(cur)); return
        cur.add(nums[i]); dfs(i + 1)      // include
        cur.removeLast();  dfs(i + 1)      // exclude''', '''
      public List<List<Integer>> subsets(int[] nums) {
          List<List<Integer>> res = new ArrayList<>();
          dfs(nums, 0, new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] nums, int i, List<Integer> cur, List<List<Integer>> res) {
          if (i == nums.length) {
              res.add(new ArrayList<>(cur));
              return;
          }
          cur.add(nums[i]);
          dfs(nums, i + 1, cur, res);
          cur.remove(cur.size() - 1);
          dfs(nums, i + 1, cur, res);
      }''', source=S_, optimal=True),
  ],
  ['Add a COPY of cur to the result; the same list keeps changing.', 'The empty subset counts.'])
T('subsets', [('new C().subsets(a(1,2,3))', '~[[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]]'), ('new C().subsets(a(0))', '~[[],[0]]')])

S = Steps(); nums = [1, 2, 3]; res = []; cur = []
def dfs(i):
    if i == len(nums):
        res.append(list(cur))
        S.add(f'All decided: record {cur}.', arr(nums, marks={j: 'muted' for j in range(3)}), text('current', cur), text('results', res)); return
    cur.append(nums[i])
    S.add(f'Include {nums[i]} → {cur}.', arr(nums, {'i': i}, marks={i: 'good'}), text('current', cur), text('results', res))
    dfs(i + 1)
    cur.pop()
    S.add(f'Backtrack: exclude {nums[i]} → {cur}.', arr(nums, {'i': i}, marks={i: 'bad'}), text('current', cur), text('results', res))
    dfs(i + 1)
S.add('For each number, branch: include it, or leave it out.', arr(nums), text('current', cur), text('results', res))
dfs(0)
save('subsets', 'nums = [1,2,3]', S)

# ---------------------------------------------------------------- Combination Sum
P('combination-sum', ['backtracking'],
  """Given distinct positive integers candidates and a target, return all unique combinations that sum to target. The same number may be used any number of times. Combinations are unique by their multiset of numbers.""",
  [('candidates = [2,3,6,7], target = 7', '[[2,2,3],[7]]'), ('candidates = [2,3,5], target = 8', '[[2,2,2,2],[2,3,3],[3,5]]')],
  ['1 ≤ candidates.length ≤ 30', '2 ≤ candidates[i] ≤ 40, all distinct', '1 ≤ target ≤ 40'],
  ['Backtracking'], 'Only ever pick candidates at index ≥ the last one picked, so [2,3] and [3,2] are never both built. Reusing the same index allows repeats.',
  [
    A('Decision tree: take again or move on', 'dfs(i, total): either add candidates[i] (and stay at i, since it can repeat) or skip to i + 1. Stop when total hits or passes target.', 'O(2^(t/m))', 'O(t/m) recursion', '''
      dfs(i, cur, total):
        if total == target: res.add(copy(cur)); return
        if i >= n or total > target: return
        cur.add(c[i]); dfs(i, cur, total + c[i]); cur.removeLast()
        dfs(i + 1, cur, total)''', '''
      public List<List<Integer>> combinationSum(int[] candidates, int target) {
          List<List<Integer>> res = new ArrayList<>();
          dfs(candidates, target, 0, 0, new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] c, int target, int i, int total, List<Integer> cur, List<List<Integer>> res) {
          if (total == target) {
              res.add(new ArrayList<>(cur));
              return;
          }
          if (i >= c.length || total > target) return;
          cur.add(c[i]);
          dfs(c, target, i, total + c[i], cur, res);
          cur.remove(cur.size() - 1);
          dfs(c, target, i + 1, total, cur, res);
      }''', source=S_),
    A('Sorted loop with pruning', 'Sort candidates. dfs(start, remaining) loops j from start; once candidates[j] > remaining, every later one is too, so break.', 'O(2^(t/m)), pruned', 'O(t/m) recursion', '''
      sort(c)
      dfs(start, remaining):
        if remaining == 0: res.add(copy(cur)); return
        for j in start..n-1:
          if c[j] > remaining: break
          cur.add(c[j]); dfs(j, remaining - c[j]); cur.removeLast()''', '''
      public List<List<Integer>> combinationSum(int[] candidates, int target) {
          Arrays.sort(candidates);
          List<List<Integer>> res = new ArrayList<>();
          dfs(candidates, 0, target, new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] c, int start, int remaining, List<Integer> cur, List<List<Integer>> res) {
          if (remaining == 0) {
              res.add(new ArrayList<>(cur));
              return;
          }
          for (int j = start; j < c.length; j++) {
              if (c[j] > remaining) break;
              cur.add(c[j]);
              dfs(c, j, remaining - c[j], cur, res);
              cur.remove(cur.size() - 1);
          }
      }''', source=S_, optimal=True),
  ],
  ['Recurse with j (not j + 1) so a number can be reused.', 'Starting each loop at start (not 0) is what prevents duplicate orderings.'])
T('combination-sum', [('new C().combinationSum(a(2,3,6,7),7)', '~[[2,2,3],[7]]'), ('new C().combinationSum(a(2,3,5),8)', '~[[2,2,2,2],[2,3,3],[3,5]]'), ('new C().combinationSum(a(2),1)', '~[]')])

S = Steps(); c = [2, 3, 6, 7]; target = 7; res = []; cur = []
def dfs(start, rem):
    if rem == 0:
        res.append(list(cur)); S.add(f'Remaining 0: record {cur}.', arr(c), text('current', cur), text('results', res), remaining=0); return
    for j in range(start, len(c)):
        if c[j] > rem:
            S.add(f'{c[j]} > remaining {rem}: stop this loop (the rest are bigger too).', arr(c, {'j': j}, marks={x: 'muted' for x in range(j, len(c))}), text('current', cur), text('results', res), remaining=rem); break
        cur.append(c[j])
        S.add(f'Pick {c[j]} → {cur}, remaining {rem - c[j]}.', arr(c, {'j': j}, marks={j: 'active'}), text('current', cur), text('results', res), remaining=rem - c[j])
        dfs(j, rem - c[j])
        cur.pop()
S.add('Sorted candidates. Each level may reuse the current number or move right, never left.', arr(c), text('current', cur), text('results', res), remaining=target)
dfs(0, target)
save('combination-sum', 'candidates = [2,3,6,7], target = 7', S)

# ---------------------------------------------------------------- Permutations
P('permutations', ['backtracking'],
  """Given an array of distinct integers, return all possible orderings (permutations), in any order.""",
  [('nums = [1,2,3]', '[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]'), ('nums = [0,1]', '[[0,1],[1,0]]')],
  ['1 ≤ nums.length ≤ 6', 'All values unique'],
  ['Backtracking'], 'Fill positions left to right; at each position try every number not used yet. n! leaves.',
  [
    A('Backtracking with a used[] array', 'Build the permutation in a list; mark numbers as used while they are in it.', 'O(n · n!)', 'O(n)', '''
      dfs():
        if len(cur) == n: res.add(copy(cur)); return
        for i in 0..n-1:
          if used[i]: continue
          used[i] = true; cur.add(nums[i]); dfs()
          cur.removeLast(); used[i] = false''', '''
      public List<List<Integer>> permute(int[] nums) {
          List<List<Integer>> res = new ArrayList<>();
          dfs(nums, new boolean[nums.length], new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] nums, boolean[] used, List<Integer> cur, List<List<Integer>> res) {
          if (cur.size() == nums.length) {
              res.add(new ArrayList<>(cur));
              return;
          }
          for (int i = 0; i < nums.length; i++) {
              if (used[i]) continue;
              used[i] = true;
              cur.add(nums[i]);
              dfs(nums, used, cur, res);
              cur.remove(cur.size() - 1);
              used[i] = false;
          }
      }''', source=S_),
    A('Swap in place', 'For position start, swap each later element into it, recurse on start + 1, then swap back.', 'O(n · n!)', 'O(n) recursion', '''
      dfs(start):
        if start == n: res.add(copy(nums)); return
        for i in start..n-1:
          swap(start, i); dfs(start + 1); swap(start, i)''', '''
      public List<List<Integer>> permute(int[] nums) {
          List<List<Integer>> res = new ArrayList<>();
          dfs(nums, 0, res);
          return res;
      }

      private void dfs(int[] nums, int start, List<List<Integer>> res) {
          if (start == nums.length) {
              List<Integer> p = new ArrayList<>();
              for (int x : nums) p.add(x);
              res.add(p);
              return;
          }
          for (int i = start; i < nums.length; i++) {
              swap(nums, start, i);
              dfs(nums, start + 1, res);
              swap(nums, start, i);
          }
      }

      private void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }''', source=S_, optimal=True),
  ],
  ['Undo the swap (or the used flag) after the recursive call; that is the "backtrack".'])
T('permutations', [('new C().permute(a(1,2,3))', '~[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]'), ('new C().permute(a(0,1))', '~[[0,1],[1,0]]'), ('new C().permute(a(1))', '~[[1]]')])

S = Steps(); nums = [1, 2, 3]; res = []
def dfs(start):
    if start == len(nums):
        res.append(list(nums)); S.add(f'All positions fixed: record {nums}.', arr(nums, marks={i: 'good' for i in range(3)}), text('results', res)); return
    for i in range(start, len(nums)):
        nums[start], nums[i] = nums[i], nums[start]
        S.add(f'Position {start}: swap in {nums[start]}.', arr(nums, {'start': start}, marks={**{x: 'done' for x in range(start)}, start: 'active'}), text('results', res))
        dfs(start + 1)
        nums[start], nums[i] = nums[i], nums[start]
S.add('Fix one position at a time by swapping each remaining number into it.', arr(nums), text('results', res))
dfs(0)
save('permutations', 'nums = [1,2,3]', S)

# ---------------------------------------------------------------- Subsets II
P('subsets-ii', ['backtracking', 'sorting'],
  """Given an integer array that may contain duplicates, return all possible subsets without duplicate subsets, in any order.""",
  [('nums = [1,2,2]', '[[],[1],[1,2],[1,2,2],[2],[2,2]]'), ('nums = [0]', '[[],[0]]')],
  ['1 ≤ nums.length ≤ 10'],
  ['Backtracking', 'Skip duplicates'], 'Sort so equal values sit together. When you decide to skip a value, skip all of its copies too; otherwise the same subset is built twice.',
  [
    A('All subsets, then dedupe', 'Sort, generate all 2ⁿ subsets, and store them in a set of lists.', 'O(n · 2ⁿ)', 'O(n · 2ⁿ)', '''
      sort(nums)
      for every subset (bitmask): set.add(subset)
      return list(set)''', '''
      public List<List<Integer>> subsetsWithDup(int[] nums) {
          Arrays.sort(nums);
          Set<List<Integer>> set = new HashSet<>();
          for (int mask = 0; mask < (1 << nums.length); mask++) {
              List<Integer> sub = new ArrayList<>();
              for (int i = 0; i < nums.length; i++) if ((mask >> i & 1) == 1) sub.add(nums[i]);
              set.add(sub);
          }
          return new ArrayList<>(set);
      }''', source=S_),
    A('Backtracking, skip equal values', 'Sort. dfs(start) records the current subset, then loops i from start; skip nums[i] if i > start and nums[i] == nums[i − 1].', 'O(n · 2ⁿ)', 'O(n) recursion', '''
      sort(nums)
      dfs(start):
        res.add(copy(cur))
        for i in start..n-1:
          if i > start and nums[i] == nums[i-1]: continue
          cur.add(nums[i]); dfs(i + 1); cur.removeLast()''', '''
      public List<List<Integer>> subsetsWithDup(int[] nums) {
          Arrays.sort(nums);
          List<List<Integer>> res = new ArrayList<>();
          dfs(nums, 0, new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] nums, int start, List<Integer> cur, List<List<Integer>> res) {
          res.add(new ArrayList<>(cur));
          for (int i = start; i < nums.length; i++) {
              if (i > start && nums[i] == nums[i - 1]) continue;
              cur.add(nums[i]);
              dfs(nums, i + 1, cur, res);
              cur.remove(cur.size() - 1);
          }
      }''', source=S_, optimal=True),
  ],
  ['The check is i > start (not i > 0): the first copy at each level is allowed, later copies at the SAME level are skipped.', 'Sort first, or duplicates are not adjacent.'])
T('subsets-ii', [('new C().subsetsWithDup(a(1,2,2))', '~[[],[1],[1,2],[1,2,2],[2],[2,2]]'), ('new C().subsetsWithDup(a(0))', '~[[],[0]]'), ('new C().subsetsWithDup(a(4,4,4,1,4))', '~[[],[1],[1,4],[1,4,4],[1,4,4,4],[1,4,4,4,4],[4],[4,4],[4,4,4],[4,4,4,4]]')])

S = Steps(); nums = [1, 2, 2]; res = []; cur = []
def dfs(start):
    res.append(list(cur))
    S.add(f'Record {cur}.', arr(nums, {'start': start} if start < 3 else None), text('current', cur), text('results', res))
    for i in range(start, len(nums)):
        if i > start and nums[i] == nums[i - 1]:
            S.add(f'Index {i}: another 2 at the same level. Skip it, or [..., 2] would be built twice.', arr(nums, {'i': i}, marks={i: 'muted'}), text('current', cur), text('results', res)); continue
        cur.append(nums[i]); dfs(i + 1); cur.pop()
S.add('Sorted: [1,2,2]. Each level loops over choices but skips a value equal to the previous choice.', arr(nums), text('current', cur), text('results', res))
dfs(0)
save('subsets-ii', 'nums = [1,2,2]', S)

# ---------------------------------------------------------------- Combination Sum II
P('combination-sum-ii', ['backtracking', 'sorting'],
  """Given candidates (which may contain duplicates) and a target, return all unique combinations that sum to target, using each candidate at most once.""",
  [('candidates = [10,1,2,7,6,1,5], target = 8', '[[1,1,6],[1,2,5],[1,7],[2,6]]'), ('candidates = [2,5,2,1,2], target = 5', '[[1,2,2],[5]]')],
  ['1 ≤ candidates.length ≤ 100', '1 ≤ candidates[i] ≤ 50', '1 ≤ target ≤ 30'],
  ['Backtracking', 'Skip duplicates'], 'Like Combination Sum, but recurse with i + 1 (each element once) and, as in Subsets II, skip equal values at the same level.',
  [
    A('All combinations, then dedupe', 'Backtrack over every subset that hits the target and put sorted combinations in a set.', 'O(n · 2ⁿ)', 'O(n · 2ⁿ)', '''
      sort(c)
      dfs(i, cur, total): include/exclude each element; when total == target: set.add(copy(cur))
      return list(set)''', '''
      public List<List<Integer>> combinationSum2(int[] candidates, int target) {
          Arrays.sort(candidates);
          Set<List<Integer>> set = new HashSet<>();
          dfs(candidates, target, 0, 0, new ArrayList<>(), set);
          return new ArrayList<>(set);
      }

      private void dfs(int[] c, int target, int i, int total, List<Integer> cur, Set<List<Integer>> set) {
          if (total == target) {
              set.add(new ArrayList<>(cur));
              return;
          }
          if (i == c.length || total > target) return;
          cur.add(c[i]);
          dfs(c, target, i + 1, total + c[i], cur, set);
          cur.remove(cur.size() - 1);
          dfs(c, target, i + 1, total, cur, set);
      }''', source=S_),
    A('Sorted backtracking, skip equal values', 'Sort. Loop i from start; skip if i > start and c[i] == c[i − 1]; break once c[i] > remaining; recurse with i + 1.', 'O(2ⁿ)', 'O(n) recursion', '''
      sort(c)
      dfs(start, remaining):
        if remaining == 0: res.add(copy(cur)); return
        for i in start..n-1:
          if i > start and c[i] == c[i-1]: continue
          if c[i] > remaining: break
          cur.add(c[i]); dfs(i + 1, remaining - c[i]); cur.removeLast()''', '''
      public List<List<Integer>> combinationSum2(int[] candidates, int target) {
          Arrays.sort(candidates);
          List<List<Integer>> res = new ArrayList<>();
          dfs(candidates, 0, target, new ArrayList<>(), res);
          return res;
      }

      private void dfs(int[] c, int start, int remaining, List<Integer> cur, List<List<Integer>> res) {
          if (remaining == 0) {
              res.add(new ArrayList<>(cur));
              return;
          }
          for (int i = start; i < c.length; i++) {
              if (i > start && c[i] == c[i - 1]) continue;
              if (c[i] > remaining) break;
              cur.add(c[i]);
              dfs(c, i + 1, remaining - c[i], cur, res);
              cur.remove(cur.size() - 1);
          }
      }''', source=S_, optimal=True),
  ],
  ['Recurse with i + 1 (each candidate used once), unlike Combination Sum.', 'Skip with i > start, not i > 0, or you lose combinations like [1,1,6].'])
T('combination-sum-ii', [('new C().combinationSum2(a(10,1,2,7,6,1,5),8)', '~[[1,1,6],[1,2,5],[1,7],[2,6]]'), ('new C().combinationSum2(a(2,5,2,1,2),5)', '~[[1,2,2],[5]]'), ('new C().combinationSum2(a(2),1)', '~[]')])

S = Steps(); c = sorted([10, 1, 2, 7, 6, 1, 5]); target = 8; res = []; cur = []
def dfs(start, rem):
    if rem == 0:
        res.append(list(cur)); S.add(f'Remaining 0: record {cur}.', arr(c), text('current', cur), text('results', res)); return
    for i in range(start, len(c)):
        if i > start and c[i] == c[i - 1]:
            S.add(f'Skip the second {c[i]} at this level (duplicate choice).', arr(c, {'i': i}, marks={i: 'muted'}), text('current', cur), text('results', res), remaining=rem); continue
        if c[i] > rem: break
        cur.append(c[i]); dfs(i + 1, rem - c[i]); cur.pop()
S.add(f'Sorted: {c}. Each number used at most once; equal numbers are not tried twice at the same level.', arr(c), text('current', cur), text('results', res), remaining=target)
dfs(0, target)
S.steps = S.steps[:18] + [S.steps[-1]] if len(S.steps) > 19 else S.steps
save('combination-sum-ii', 'candidates = [10,1,2,7,6,1,5], target = 8', S)

# ---------------------------------------------------------------- Word Search
P('word-search', ['backtracking', 'dfs', 'matrix'],
  """Given an m×n grid of letters and a word, return true if the word can be formed by a path of horizontally or vertically adjacent cells, using each cell at most once.""",
  [('board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "ABCCED"', 'true'), ('same board, word = "SEE"', 'true'), ('same board, word = "ABCB"', 'false')],
  ['1 ≤ m, n ≤ 6', '1 ≤ word.length ≤ 15'],
  ['Backtracking on a grid'], 'Start a DFS from every cell matching word[0]. Mark a cell as visited while it is on the path, and unmark it when you back out.',
  [
    A('Backtracking DFS', 'dfs(r, c, i): fail if out of bounds, already used, or board[r][c] != word[i]. Mark, try the 4 neighbours for i + 1, unmark.', 'O(m·n · 4^L)', 'O(L) recursion', '''
      for each cell: if dfs(r, c, 0): return true
      dfs(r, c, i):
        if i == len(word): return true
        if out of bounds or board[r][c] != word[i]: return false
        tmp = board[r][c]; board[r][c] = '#'
        found = dfs in 4 directions with i + 1
        board[r][c] = tmp
        return found''', '''
      public boolean exist(char[][] board, String word) {
          for (int r = 0; r < board.length; r++)
              for (int c = 0; c < board[0].length; c++)
                  if (dfs(board, word, r, c, 0)) return true;
          return false;
      }

      private boolean dfs(char[][] b, String w, int r, int c, int i) {
          if (i == w.length()) return true;
          if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i)) return false;
          char tmp = b[r][c];
          b[r][c] = '#';
          boolean found = dfs(b, w, r + 1, c, i + 1) || dfs(b, w, r - 1, c, i + 1)
                       || dfs(b, w, r, c + 1, i + 1) || dfs(b, w, r, c - 1, i + 1);
          b[r][c] = tmp;
          return found;
      }''', source=S_),
    A('Backtracking with pruning', 'Before searching: if the board has fewer copies of any letter than the word needs, return false. And if the last letter is rarer on the board than the first, search the reversed word; fewer starting points.', 'O(m·n · 4^L) worst, much faster in practice', 'O(L)', '''
      if any letter count(word) > count(board): return false
      if count(board, word.last) < count(board, word.first): word = reverse(word)
      run the same backtracking DFS''', '''
      public boolean exist(char[][] board, String word) {
          int[] have = new int[128], need = new int[128];
          for (char[] row : board) for (char ch : row) have[ch]++;
          for (char ch : word.toCharArray()) if (++need[ch] > have[ch]) return false;
          if (have[word.charAt(word.length() - 1)] < have[word.charAt(0)]) word = new StringBuilder(word).reverse().toString();
          for (int r = 0; r < board.length; r++)
              for (int c = 0; c < board[0].length; c++)
                  if (dfs(board, word, r, c, 0)) return true;
          return false;
      }

      private boolean dfs(char[][] b, String w, int r, int c, int i) {
          if (i == w.length()) return true;
          if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i)) return false;
          char tmp = b[r][c];
          b[r][c] = '#';
          boolean found = dfs(b, w, r + 1, c, i + 1) || dfs(b, w, r - 1, c, i + 1)
                       || dfs(b, w, r, c + 1, i + 1) || dfs(b, w, r, c - 1, i + 1);
          b[r][c] = tmp;
          return found;
      }''', source=S_, optimal=True),
  ],
  ['Restore the cell after exploring, or other paths see it as used.', 'Checking i == word.length() before the bounds check lets a word that ends at the grid edge succeed.'])
T('word-search', [('new C().exist(cg("ABCE","SFCS","ADEE"),"ABCCED")', 'true'), ('new C().exist(cg("ABCE","SFCS","ADEE"),"SEE")', 'true'), ('new C().exist(cg("ABCE","SFCS","ADEE"),"ABCB")', 'false'), ('new C().exist(cg("a"),"a")', 'true')])

board = [list('ABCE'), list('SFCS'), list('ADEE')]; word = 'ABCCED'
S = Steps(); path = []
S.add(f'Find "{word}". Try every start cell; extend the path to neighbours matching the next letter.', grid(board))
def dfs(r, c, i):
    if i == len(word): return True
    if r < 0 or c < 0 or r >= 3 or c >= 4 or (r, c) in path or board[r][c] != word[i]: return False
    path.append((r, c))
    S.add(f'"{word[i]}" matches at ({r},{c}). Path: {"".join(board[a][b] for a, b in path)}.', grid(board, {**{p: 'window' for p in path[:-1]}, (r, c): 'active'}))
    ok = dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1)
    if not ok:
        path.pop(); S.add(f'Dead end from ({r},{c}): un-mark it and back up.', grid(board, {p: 'window' for p in path} | {(r, c): 'bad'}))
    return ok
for r in range(3):
    for c in range(4):
        if dfs(r, c, 0): break
    else: continue
    break
S.add(f'Whole word found: {"".join(board[a][b] for a, b in path)}. Return true.', grid(board, {p: 'found' for p in path}))
save('word-search', 'board 3×4, word = "ABCCED"', S, approach='Backtracking DFS')

# ---------------------------------------------------------------- Palindrome Partitioning
P('palindrome-partitioning', ['backtracking', 'dynamic-programming', 'string'],
  """Given a string s, split it into pieces so that every piece is a palindrome. Return all such partitions.""",
  [('s = "aab"', '[["a","a","b"],["aa","b"]]'), ('s = "a"', '[["a"]]')],
  ['1 ≤ s.length ≤ 16', 'Lowercase English letters'],
  ['Backtracking'], 'Choose the first piece: try every prefix s[start..end] that is a palindrome, then partition the rest the same way.',
  [
    A('Backtracking with a palindrome check', 'dfs(start): if start == n record the pieces. For end from start to n − 1, if s[start..end] is a palindrome, add it, recurse from end + 1, remove it.', 'O(n · 2ⁿ)', 'O(n)', '''
      dfs(start):
        if start == n: res.add(copy(parts)); return
        for end in start..n-1:
          if isPal(start, end):
            parts.add(s[start..end]); dfs(end + 1); parts.removeLast()''', '''
      public List<List<String>> partition(String s) {
          List<List<String>> res = new ArrayList<>();
          dfs(s, 0, new ArrayList<>(), res);
          return res;
      }

      private void dfs(String s, int start, List<String> parts, List<List<String>> res) {
          if (start == s.length()) {
              res.add(new ArrayList<>(parts));
              return;
          }
          for (int end = start; end < s.length(); end++) {
              if (isPal(s, start, end)) {
                  parts.add(s.substring(start, end + 1));
                  dfs(s, end + 1, parts, res);
                  parts.remove(parts.size() - 1);
              }
          }
      }

      private boolean isPal(String s, int l, int r) {
          while (l < r) if (s.charAt(l++) != s.charAt(r--)) return false;
          return true;
      }''', source=S_),
    A('Backtracking with a palindrome table', 'Precompute pal[i][j] = s[i] == s[j] and (j − i < 2 or pal[i+1][j−1]). Each check is then O(1).', 'O(n · 2ⁿ)', 'O(n²)', '''
      for i from n-1 down to 0, j from i to n-1:
        pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i+1][j-1])
      same dfs, using pal[start][end]''', '''
      public List<List<String>> partition(String s) {
          int n = s.length();
          boolean[][] pal = new boolean[n][n];
          for (int i = n - 1; i >= 0; i--)
              for (int j = i; j < n; j++)
                  pal[i][j] = s.charAt(i) == s.charAt(j) && (j - i < 2 || pal[i + 1][j - 1]);
          List<List<String>> res = new ArrayList<>();
          dfs(s, 0, pal, new ArrayList<>(), res);
          return res;
      }

      private void dfs(String s, int start, boolean[][] pal, List<String> parts, List<List<String>> res) {
          if (start == s.length()) {
              res.add(new ArrayList<>(parts));
              return;
          }
          for (int end = start; end < s.length(); end++) {
              if (!pal[start][end]) continue;
              parts.add(s.substring(start, end + 1));
              dfs(s, end + 1, pal, parts, res);
              parts.remove(parts.size() - 1);
          }
      }''', source=S_, optimal=True),
  ],
  ['Fill the table from the bottom row up: pal[i][j] depends on pal[i+1][j-1].'])
T('palindrome-partitioning', [('new C().partition("aab")', '~[[a,a,b],[aa,b]]'), ('new C().partition("a")', '~[[a]]'), ('new C().partition("efe")', '~[[e,f,e],[efe]]')])

S = Steps(); s = 'aab'; res = []; parts = []
def dfs(start):
    if start == len(s):
        res.append(list(parts)); S.add(f'Reached the end: record {parts}.', arr(list(s)), text('pieces', parts), text('results', res)); return
    for end in range(start, len(s)):
        piece = s[start:end + 1]
        if piece == piece[::-1]:
            parts.append(piece)
            S.add(f'"{piece}" is a palindrome: take it.', arr(list(s), rng=(start, end), marks={i: 'good' for i in range(start, end + 1)}), text('pieces', parts), text('results', res))
            dfs(end + 1); parts.pop()
        else:
            S.add(f'"{piece}" is not a palindrome: skip.', arr(list(s), rng=(start, end), marks={i: 'bad' for i in range(start, end + 1)}), text('pieces', parts), text('results', res))
S.add('Pick the first piece (any palindromic prefix), then partition the rest.', arr(list(s)), text('pieces', parts), text('results', res))
dfs(0)
save('palindrome-partitioning', 's = "aab"', S)

# ---------------------------------------------------------------- Letter Combinations of a Phone Number
P('letter-combinations-of-a-phone-number', ['backtracking', 'string'],
  """Given a string of digits 2–9, return every letter combination they could represent on a phone keypad (2 = abc, 3 = def, …, 9 = wxyz). Return [] for an empty input.""",
  [('digits = "23"', '["ad","ae","af","bd","be","bf","cd","ce","cf"]'), ('digits = ""', '[]')],
  ['0 ≤ digits.length ≤ 4', 'Digits 2–9'],
  ['Backtracking'], 'One level per digit, one branch per letter on that key. Every full-length path is a combination.',
  [
    A('Iterative (queue)', 'Start with [""]. For each digit, replace every partial string with one copy per letter of that digit.', 'O(n · 4ⁿ)', 'O(n · 4ⁿ)', '''
      res = [""]
      for d in digits:
        res = [p + ch for p in res for ch in keys[d]]
      return digits empty ? [] : res''', '''
      public List<String> letterCombinations(String digits) {
          if (digits.isEmpty()) return new ArrayList<>();
          String[] keys = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};
          List<String> res = new ArrayList<>(List.of(""));
          for (char d : digits.toCharArray()) {
              List<String> next = new ArrayList<>();
              for (String p : res) for (char ch : keys[d - '0'].toCharArray()) next.add(p + ch);
              res = next;
          }
          return res;
      }''', source=S_),
    A('Backtracking', 'dfs(i): if i == n, record the string. Otherwise append each letter of digits[i], recurse, remove it.', 'O(n · 4ⁿ)', 'O(n) recursion', '''
      dfs(i):
        if i == len(digits): res.add(cur); return
        for ch in keys[digits[i]]:
          cur.append(ch); dfs(i + 1); cur.removeLast()''', '''
      private static final String[] KEYS = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

      public List<String> letterCombinations(String digits) {
          List<String> res = new ArrayList<>();
          if (!digits.isEmpty()) dfs(digits, 0, new StringBuilder(), res);
          return res;
      }

      private void dfs(String digits, int i, StringBuilder cur, List<String> res) {
          if (i == digits.length()) {
              res.add(cur.toString());
              return;
          }
          for (char ch : KEYS[digits.charAt(i) - '0'].toCharArray()) {
              cur.append(ch);
              dfs(digits, i + 1, cur, res);
              cur.deleteCharAt(cur.length() - 1);
          }
      }''', source=S_, optimal=True),
  ],
  ['Empty input must return [], not [""].', '7 and 9 have four letters.'])
T('letter-combinations-of-a-phone-number', [('new C().letterCombinations("23")', '~[ad,ae,af,bd,be,bf,cd,ce,cf]'), ('new C().letterCombinations("")', '[]'), ('new C().letterCombinations("2")', '~[a,b,c]')])

S = Steps(); digits = '23'; keys = {'2': 'abc', '3': 'def'}; res = []; cur = []
def dfs(i):
    if i == len(digits):
        res.append(''.join(cur)); S.add(f'Full length: record "{"".join(cur)}".', arr(list(digits)), text('current', '"' + ''.join(cur) + '"'), text('results', res)); return
    for ch in keys[digits[i]]:
        cur.append(ch)
        if i == 0: S.add(f'Digit {digits[i]}: pick "{ch}".', arr(list(digits), {'i': i}, marks={i: 'active'}), text('current', '"' + ''.join(cur) + '"'), text('results', res))
        dfs(i + 1); cur.pop()
S.add('2 → abc, 3 → def. One level per digit, one branch per letter.', arr(list(digits)), mp('keys', [('2', 'abc'), ('3', 'def')]), text('results', res))
dfs(0)
save('letter-combinations-of-a-phone-number', 'digits = "23"', S)

# ---------------------------------------------------------------- N-Queens
P('n-queens', ['backtracking'],
  """Place n queens on an n×n chessboard so that no two attack each other (no shared row, column or diagonal). Return every distinct board, with "Q" for a queen and "." for empty.""",
  [('n = 4', '[[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]]'), ('n = 1', '[["Q"]]')],
  ['1 ≤ n ≤ 9'],
  ['Backtracking with sets'], 'Place one queen per row. A square (r, c) is safe if its column, its "\\" diagonal (r − c) and its "/" diagonal (r + c) are all unused.',
  [
    A('Backtracking, scan the board', 'Place row by row; check safety by scanning the column and both diagonals above the row.', 'O(n! · n)', 'O(n²)', '''
      dfs(r):
        if r == n: res.add(board); return
        for c in 0..n-1:
          if safe(r, c) (scan column and diagonals above):
            board[r][c] = 'Q'; dfs(r + 1); board[r][c] = '.\'''', '''
      public List<List<String>> solveNQueens(int n) {
          char[][] b = new char[n][n];
          for (char[] row : b) Arrays.fill(row, '.');
          List<List<String>> res = new ArrayList<>();
          dfs(b, 0, res);
          return res;
      }

      private void dfs(char[][] b, int r, List<List<String>> res) {
          int n = b.length;
          if (r == n) {
              List<String> board = new ArrayList<>();
              for (char[] row : b) board.add(new String(row));
              res.add(board);
              return;
          }
          for (int c = 0; c < n; c++) {
              if (!safe(b, r, c)) continue;
              b[r][c] = 'Q';
              dfs(b, r + 1, res);
              b[r][c] = '.';
          }
      }

      private boolean safe(char[][] b, int r, int c) {
          for (int i = r - 1, d = 1; i >= 0; i--, d++) {
              if (b[i][c] == 'Q') return false;
              if (c - d >= 0 && b[i][c - d] == 'Q') return false;
              if (c + d < b.length && b[i][c + d] == 'Q') return false;
          }
          return true;
      }''', source=S_),
    A('Backtracking with column and diagonal sets', 'Keep three boolean arrays: cols[c], posDiag[r + c], negDiag[r − c + n]. A square is safe in O(1).', 'O(n!)', 'O(n)', '''
      dfs(r):
        if r == n: res.add(board); return
        for c in 0..n-1:
          if cols[c] or pos[r+c] or neg[r-c+n]: continue
          mark all three; board[r][c] = 'Q'
          dfs(r + 1)
          unmark all three; board[r][c] = '.\'''', '''
      public List<List<String>> solveNQueens(int n) {
          char[][] b = new char[n][n];
          for (char[] row : b) Arrays.fill(row, '.');
          List<List<String>> res = new ArrayList<>();
          dfs(b, 0, new boolean[n], new boolean[2 * n], new boolean[2 * n], res);
          return res;
      }

      private void dfs(char[][] b, int r, boolean[] cols, boolean[] pos, boolean[] neg, List<List<String>> res) {
          int n = b.length;
          if (r == n) {
              List<String> board = new ArrayList<>();
              for (char[] row : b) board.add(new String(row));
              res.add(board);
              return;
          }
          for (int c = 0; c < n; c++) {
              if (cols[c] || pos[r + c] || neg[r - c + n]) continue;
              cols[c] = pos[r + c] = neg[r - c + n] = true;
              b[r][c] = 'Q';
              dfs(b, r + 1, cols, pos, neg, res);
              b[r][c] = '.';
              cols[c] = pos[r + c] = neg[r - c + n] = false;
          }
      }''', source=S_, optimal=True),
  ],
  ['r − c can be negative: shift it by n to use it as an index.', 'Only one queen per row, so you never need a row set.'])
T('n-queens', [('new C().solveNQueens(4)', '~[[..Q.,Q...,...Q,.Q..],[.Q..,...Q,Q...,..Q.]]'), ('new C().solveNQueens(1)', '~[[Q]]'), ('new C().solveNQueens(6).size()', '4')])

S = Steps(); n = 4; board = [['.'] * n for _ in range(n)]; cols = set(); pos = set(); neg = set(); found = [0]
def dfs(r):
    if found[0]: return
    if r == n:
        found[0] = 1; S.add('All 4 queens placed: record this board.', grid(board, {(i, j): 'found' for i in range(n) for j in range(n) if board[i][j] == 'Q'})); return
    for c in range(n):
        if found[0]: return
        if c in cols or r + c in pos or r - c in neg:
            continue
        cols.add(c); pos.add(r + c); neg.add(r - c); board[r][c] = 'Q'
        S.add(f'Row {r}: column {c} is safe. Place a queen.', grid(board, {(i, j): 'good' for i in range(n) for j in range(n) if board[i][j] == 'Q'} | {(r, c): 'active'}), cols=sorted(cols))
        dfs(r + 1)
        if found[0]: return
        cols.discard(c); pos.discard(r + c); neg.discard(r - c); board[r][c] = '.'
        S.add(f'No safe square in row {r + 1} below this: remove the queen at ({r},{c}) and try the next column.', grid(board, {(i, j): 'good' for i in range(n) for j in range(n) if board[i][j] == 'Q'} | {(r, c): 'bad'}), cols=sorted(cols))
S.add('One queen per row. A square is safe if its column and both diagonals are free.', grid(board))
dfs(0)
save('n-queens', 'n = 4 (first solution)', S)
