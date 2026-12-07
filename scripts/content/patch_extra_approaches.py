"""One-off: insert well-known approaches that were missing from the first 63 into their batch scripts.
Each entry inserts A(...) source before the approach whose name is given (within that problem's P(...) call)."""
import os, re

HERE = os.path.dirname(__file__)

PATCHES = [
 ('01_arrays_hashing.py', 'two-sum', 'One-pass HashMap', '''    A('Sort indices + two pointers', 'Sort the indices by value (so original positions survive), then move two pointers inward like Two Sum II.', 'O(n log n)', 'O(n)', \'\'\'
      idx = indices 0..n-1 sorted by nums[idx]
      l = 0, r = n - 1
      while l < r:
        sum = nums[idx[l]] + nums[idx[r]]
        if sum == target: return [idx[l], idx[r]]
        if sum < target: l++ else: r--\'\'\', \'\'\'
      public int[] twoSum(int[] nums, int target) {
          Integer[] idx = new Integer[nums.length];
          for (int i = 0; i < nums.length; i++) idx[i] = i;
          Arrays.sort(idx, (x, y) -> Integer.compare(nums[x], nums[y]));
          int l = 0, r = nums.length - 1;
          while (l < r) {
              int sum = nums[idx[l]] + nums[idx[r]];
              if (sum == target) return new int[]{idx[l], idx[r]};
              if (sum < target) l++;
              else r--;
          }
          return new int[0];
      }\'\'\', source='added'),
'''),
 ('01_arrays_hashing.py', 'top-k-frequent-elements', 'Bucket sort', '''    A('Quickselect', 'Count, then partition the distinct numbers by frequency (like quicksort) until the k most frequent sit at the end. One side is discarded each round.', 'O(n) average, O(n²) worst', 'O(n)', \'\'\'
      count = map num -> freq; u = distinct nums
      target = len(u) - k
      quickselect on u by count until pivot index == target
      return u[target ..]\'\'\', \'\'\'
      public int[] topKFrequent(int[] nums, int k) {
          Map<Integer, Integer> count = new HashMap<>();
          for (int x : nums) count.merge(x, 1, Integer::sum);
          int[] u = count.keySet().stream().mapToInt(Integer::intValue).toArray();
          int target = u.length - k, lo = 0, hi = u.length - 1;
          Random rnd = new Random(7);
          while (lo < hi) {
              int p = partition(u, lo, hi, lo + rnd.nextInt(hi - lo + 1), count);
              if (p == target) break;
              if (p < target) lo = p + 1;
              else hi = p - 1;
          }
          return Arrays.copyOfRange(u, target, u.length);
      }

      private int partition(int[] u, int lo, int hi, int pivotIdx, Map<Integer, Integer> count) {
          int pf = count.get(u[pivotIdx]);
          swap(u, pivotIdx, hi);
          int store = lo;
          for (int i = lo; i < hi; i++) if (count.get(u[i]) < pf) swap(u, store++, i);
          swap(u, store, hi);
          return store;
      }

      private void swap(int[] u, int i, int j) { int t = u[i]; u[i] = u[j]; u[j] = t; }\'\'\', source='added'),
'''),
 ('01_arrays_hashing.py', 'encode-and-decode-strings', 'Length + # prefix', '''    A('Fixed-width length header', 'Write every length as exactly 4 digits (e.g. "0005Hello"), so the decoder always reads 4 chars of length and then that many chars. Works because lengths are < 10000.', 'O(n)', 'O(n)', \'\'\'
      encode: for s in strs: out += pad4(len(s)) + s
      decode: i = 0
        while i < len(s):
          len = int(s[i..i+4)); res.add(s[i+4 .. i+4+len)); i += 4 + len\'\'\', \'\'\'
      public String encode(List<String> strs) {
          StringBuilder sb = new StringBuilder();
          for (String s : strs) sb.append(String.format("%04d", s.length())).append(s);
          return sb.toString();
      }

      public List<String> decode(String s) {
          List<String> res = new ArrayList<>();
          int i = 0;
          while (i < s.length()) {
              int len = Integer.parseInt(s.substring(i, i + 4));
              res.add(s.substring(i + 4, i + 4 + len));
              i += 4 + len;
          }
          return res;
      }\'\'\', source='added'),
'''),
 ('02_two_pointers.py', '3sum', 'Sort + fixed pointer + two pointers', '''    A('Fix one, hash set for the third', 'For each i, walk j > i and look up −(nums[i] + nums[j]) in a set of values seen between i and j. Sort first and store sorted triplets in a set to drop duplicates.', 'O(n²)', 'O(n)', \'\'\'
      sort(nums); res = set
      for i in 0..n-1:
        seen = empty set
        for j in i+1..n-1:
          need = -(nums[i] + nums[j])
          if need in seen: res.add([nums[i], need, nums[j]])
          seen.add(nums[j])
      return list(res)\'\'\', \'\'\'
      public List<List<Integer>> threeSum(int[] nums) {
          Arrays.sort(nums);
          Set<List<Integer>> res = new HashSet<>();
          for (int i = 0; i < nums.length; i++) {
              Set<Integer> seen = new HashSet<>();
              for (int j = i + 1; j < nums.length; j++) {
                  int need = -(nums[i] + nums[j]);
                  if (seen.contains(need)) res.add(Arrays.asList(nums[i], need, nums[j]));
                  seen.add(nums[j]);
              }
          }
          return new ArrayList<>(res);
      }\'\'\', source='added'),
'''),
 ('02_two_pointers.py', 'trapping-rain-water', 'Two pointers', '''    A('Monotonic stack', 'Keep a decreasing stack of indices. A taller bar closes a "bowl": pop the bottom, and the water above it is (min(left wall, right wall) − bottom) × width between the walls.', 'O(n)', 'O(n)', \'\'\'
      stack = []; res = 0
      for i in 0..n-1:
        while stack and h[i] > h[stack.top]:
          bottom = pop()
          if stack empty: break
          left = stack.top
          res += (min(h[left], h[i]) - h[bottom]) * (i - left - 1)
        push(i)
      return res\'\'\', \'\'\'
      public int trap(int[] height) {
          Deque<Integer> st = new ArrayDeque<>();
          int res = 0;
          for (int i = 0; i < height.length; i++) {
              while (!st.isEmpty() && height[i] > height[st.peek()]) {
                  int bottom = st.pop();
                  if (st.isEmpty()) break;
                  int left = st.peek();
                  res += (Math.min(height[left], height[i]) - height[bottom]) * (i - left - 1);
              }
              st.push(i);
          }
          return res;
      }\'\'\', source='added'),
'''),
 ('05_binary_search.py', 'search-a-2d-matrix', 'Binary search twice', '''    A('Staircase from the top-right', 'Start at the top-right corner. Too big → move left (the whole column below is bigger); too small → move down (the whole row to the left is smaller).', 'O(m + n)', 'O(1)', \'\'\'
      r = 0, c = n - 1
      while r < m and c >= 0:
        if matrix[r][c] == target: return true
        if matrix[r][c] > target: c--
        else: r++
      return false\'\'\', \'\'\'
      public boolean searchMatrix(int[][] matrix, int target) {
          int r = 0, c = matrix[0].length - 1;
          while (r < matrix.length && c >= 0) {
              if (matrix[r][c] == target) return true;
              if (matrix[r][c] > target) c--;
              else r++;
          }
          return false;
      }\'\'\', source='added'),
'''),
 ('05_binary_search.py', 'search-in-rotated-sorted-array', 'Binary search on the sorted half', '''    A('Find the pivot, then binary search', 'First binary-search the index of the minimum (the rotation point). Both sides of it are sorted: pick the side whose range holds the target and run a normal binary search there.', 'O(log n)', 'O(1)', \'\'\'
      lo = 0, hi = n - 1
      while lo < hi:                 // find the minimum's index
        mid = (lo + hi) / 2
        if nums[mid] > nums[hi]: lo = mid + 1 else: hi = mid
      pivot = lo
      if target in nums[pivot .. n-1] range: search there
      else: search nums[0 .. pivot-1]\'\'\', \'\'\'
      public int search(int[] nums, int target) {
          int n = nums.length, lo = 0, hi = n - 1;
          while (lo < hi) {
              int mid = (lo + hi) / 2;
              if (nums[mid] > nums[hi]) lo = mid + 1;
              else hi = mid;
          }
          int pivot = lo;
          if (target >= nums[pivot] && target <= nums[n - 1]) return bs(nums, pivot, n - 1, target);
          return bs(nums, 0, pivot - 1, target);
      }

      private int bs(int[] nums, int lo, int hi, int target) {
          while (lo <= hi) {
              int mid = lo + (hi - lo) / 2;
              if (nums[mid] == target) return mid;
              if (nums[mid] < target) lo = mid + 1;
              else hi = mid - 1;
          }
          return -1;
      }\'\'\', source='added'),
'''),
 ('05_binary_search.py', 'time-based-key-value-store', 'Map + binary search for the floor', '''    A('Map of TreeMaps', 'Store each key\\'s history in a TreeMap<time, value>; floorEntry(t) returns the latest entry at or before t. Works even if set times are not increasing.', 'set O(log n), get O(log n)', 'O(n)', \'\'\'
      set(key, v, t): map[key].put(t, v)
      get(key, t): e = map[key].floorEntry(t)
                   return e ? e.value : ""\'\'\', \'\'\'
      class TimeMap {
          private final Map<String, TreeMap<Integer, String>> map = new HashMap<>();

          public void set(String key, String value, int timestamp) {
              map.computeIfAbsent(key, k -> new TreeMap<>()).put(timestamp, value);
          }

          public String get(String key, int timestamp) {
              TreeMap<Integer, String> t = map.get(key);
              if (t == null) return "";
              Map.Entry<Integer, String> e = t.floorEntry(timestamp);
              return e == null ? "" : e.getValue();
          }
      }\'\'\', source='added'),
'''),
 ('06_linked_list.py', 'find-the-duplicate-number', 'HashSet', '''    A('Sorting', 'Sort, then the duplicate sits next to itself. Modifies the array.', 'O(n log n)', 'O(1)', \'\'\'
      sort(nums)
      for i in 1..n: if nums[i] == nums[i-1]: return nums[i]\'\'\', \'\'\'
      public int findDuplicate(int[] nums) {
          int[] c = nums.clone(); // clone so callers' array is untouched; sort in place to save space
          Arrays.sort(c);
          for (int i = 1; i < c.length; i++) if (c[i] == c[i - 1]) return c[i];
          return -1;
      }\'\'\', source='added'),
'''),
 ('06_linked_list.py', 'find-the-duplicate-number', 'Mark visited by negating', '''    A('Binary search on the value range', 'Pigeonhole: if more than mid numbers are ≤ mid, the duplicate is in [1, mid]. Binary-search the value, counting each time. Does not modify the array.', 'O(n log n)', 'O(1)', \'\'\'
      lo = 1, hi = n
      while lo < hi:
        mid = (lo + hi) / 2
        cnt = count of x in nums with x <= mid
        if cnt > mid: hi = mid else: lo = mid + 1
      return lo\'\'\', \'\'\'
      public int findDuplicate(int[] nums) {
          int lo = 1, hi = nums.length - 1;
          while (lo < hi) {
              int mid = (lo + hi) / 2, cnt = 0;
              for (int x : nums) if (x <= mid) cnt++;
              if (cnt > mid) hi = mid;
              else lo = mid + 1;
          }
          return lo;
      }\'\'\', source='added'),
'''),
 ('06_linked_list.py', 'merge-k-sorted-lists', 'Merge one by one', '''    A('Collect and sort', 'Put every value in an array, sort it, and build a new list.', 'O(N log N)', 'O(N)', \'\'\'
      vals = all values from all lists
      sort(vals)
      build a list from vals\'\'\', \'\'\'
      public ListNode mergeKLists(ListNode[] lists) {
          List<Integer> vals = new ArrayList<>();
          for (ListNode l : lists) for (ListNode p = l; p != null; p = p.next) vals.add(p.val);
          Collections.sort(vals);
          ListNode dummy = new ListNode(0), t = dummy;
          for (int v : vals) { t.next = new ListNode(v); t = t.next; }
          return dummy.next;
      }\'\'\', source='added'),
'''),
 ('07_trees.py', 'maximum-depth-of-binary-tree', 'Recursive DFS', '''    A('Iterative DFS with a stack', 'Push (node, depth) pairs; track the largest depth popped.', 'O(n)', 'O(h)', \'\'\'
      stack = [(root, 1)]; best = 0
      while stack: (n, d) = pop(); if n: best = max(best, d); push (n.left, d+1), (n.right, d+1)\'\'\', \'\'\'
      public int maxDepth(TreeNode root) {
          Deque<Object[]> st = new ArrayDeque<>();
          st.push(new Object[]{root, 1});
          int best = 0;
          while (!st.isEmpty()) {
              Object[] top = st.pop();
              TreeNode n = (TreeNode) top[0];
              int d = (int) top[1];
              if (n == null) continue;
              best = Math.max(best, d);
              st.push(new Object[]{n.left, d + 1});
              st.push(new Object[]{n.right, d + 1});
          }
          return best;
      }\'\'\', source=S),
'''),
 ('07_trees.py', 'same-tree', 'Recursive comparison', '''    A('Iterative with a queue', 'Push pairs (p, q); pop a pair, compare, and push their left pair and right pair.', 'O(n)', 'O(w)', \'\'\'
      queue = [(p, q)]
      while queue:
        (a, b) = pop()
        if a null and b null: continue
        if a null or b null or a.val != b.val: return false
        push (a.left, b.left), (a.right, b.right)
      return true\'\'\', \'\'\'
      public boolean isSameTree(TreeNode p, TreeNode q) {
          Deque<TreeNode[]> queue = new LinkedList<>();
          queue.add(new TreeNode[]{p, q});
          while (!queue.isEmpty()) {
              TreeNode[] pair = queue.poll();
              TreeNode a = pair[0], b = pair[1];
              if (a == null && b == null) continue;
              if (a == null || b == null || a.val != b.val) return false;
              queue.add(new TreeNode[]{a.left, b.left});
              queue.add(new TreeNode[]{a.right, b.right});
          }
          return true;
      }\'\'\', source=S),
'''),
 ('07_trees.py', 'count-good-nodes-in-binary-tree', 'DFS with running max', '''    A('BFS carrying the path max', 'Queue of (node, max so far on its path). Same check, level by level.', 'O(n)', 'O(w)', \'\'\'
      queue = [(root, root.val)]; good = 0
      while queue:
        (n, mx) = pop()
        if n.val >= mx: good++
        push children with max(mx, n.val)
      return good\'\'\', \'\'\'
      public int goodNodes(TreeNode root) {
          Deque<Object[]> q = new ArrayDeque<>();
          q.add(new Object[]{root, root.val});
          int good = 0;
          while (!q.isEmpty()) {
              Object[] top = q.poll();
              TreeNode n = (TreeNode) top[0];
              int mx = (int) top[1];
              if (n.val >= mx) good++;
              int next = Math.max(mx, n.val);
              if (n.left != null) q.add(new Object[]{n.left, next});
              if (n.right != null) q.add(new Object[]{n.right, next});
          }
          return good;
      }\'\'\', source=S),
'''),
 ('08_tries.py', 'implement-trie-prefix-tree', 'Trie nodes with child arrays', '''    A('Trie nodes with HashMap children', 'Same trie, but each node keeps a Map<Character, Node>. Uses less memory when the alphabet is large or sparse; slightly slower than an array.', 'O(L) per op', 'O(total chars)', \'\'\'
      node = { children: map char -> node, end: bool }
      insert/search/startsWith walk the map exactly like the array version\'\'\', \'\'\'
      class Trie {
          private static class Node {
              Map<Character, Node> child = new HashMap<>();
              boolean end;
          }

          private final Node root = new Node();

          public void insert(String word) {
              Node n = root;
              for (char c : word.toCharArray()) n = n.child.computeIfAbsent(c, k -> new Node());
              n.end = true;
          }

          public boolean search(String word) {
              Node n = find(word);
              return n != null && n.end;
          }

          public boolean startsWith(String prefix) {
              return find(prefix) != null;
          }

          private Node find(String s) {
              Node n = root;
              for (char c : s.toCharArray()) {
                  n = n.child.get(c);
                  if (n == null) return null;
              }
              return n;
          }
      }\'\'\', source=S),
'''),
]

# Approaches appended after the optimal one (space-optimised or alternative variants).
APPEND_AFTER = [
 ('04_stack.py', 'daily-temperatures', 'Monotonic decreasing stack', '''    A('Right to left with jumps', 'Walk from the right. To find the next warmer day for i, start at j = i + 1 and jump j += res[j] (skipping days already known to be colder). No stack needed.', 'O(n)', 'O(1) extra', \'\'\'
      hottest = 0
      for i from n-1 down to 0:
        if t[i] >= hottest: hottest = t[i]; continue   // nothing warmer ahead
        j = i + 1
        while t[j] <= t[i]: j += res[j]
        res[i] = j - i\'\'\', \'\'\'
      public int[] dailyTemperatures(int[] t) {
          int n = t.length, hottest = 0;
          int[] res = new int[n];
          for (int i = n - 1; i >= 0; i--) {
              if (t[i] >= hottest) {
                  hottest = t[i];
                  continue;
              }
              int j = i + 1;
              while (t[j] <= t[i]) j += res[j];
              res[i] = j - i;
          }
          return res;
      }\'\'\', source='added'),
'''),
 ('07_trees.py', 'kth-smallest-element-in-a-bst', 'Iterative in-order, stop early', '''    A('Morris traversal', 'In-order traversal with no stack: temporarily thread each node\\'s in-order predecessor back to it, and remove the thread when you return.', 'O(n)', 'O(1)', \'\'\'
      cur = root
      while cur:
        if cur.left is null: visit(cur); cur = cur.right
        else:
          pre = rightmost node of cur.left (stop if pre.right == cur)
          if pre.right is null: pre.right = cur; cur = cur.left
          else: pre.right = null; visit(cur); cur = cur.right
      visit counts down k and returns the k-th value\'\'\', \'\'\'
      public int kthSmallest(TreeNode root, int k) {
          TreeNode cur = root;
          int ans = -1;
          while (cur != null) {
              if (cur.left == null) {
                  if (--k == 0) ans = cur.val;
                  cur = cur.right;
              } else {
                  TreeNode pre = cur.left;
                  while (pre.right != null && pre.right != cur) pre = pre.right;
                  if (pre.right == null) {
                      pre.right = cur;
                      cur = cur.left;
                  } else {
                      pre.right = null;
                      if (--k == 0) ans = cur.val;
                      cur = cur.right;
                  }
              }
          }
          return ans; // finishes the walk so every temporary thread is removed
      }\'\'\', source=S),
'''),
]


def patch(fname, slug, anchor, code, after=False):
    path = os.path.join(HERE, fname)
    s = open(path).read()
    start = s.index(f"P('{slug}'")
    nxt = s.find("\nP('", start + 1)
    end = nxt if nxt != -1 else len(s)
    block = s[start:end]
    marker = f"    A('{anchor}',"
    i = block.index(marker)
    name = re.match(r"\s*A\('([^']+)'", code).group(1)
    if f"A('{name}'" in block:
        return False
    if after:
        # insert after the approach that starts at i: find the next "    A(" or the closing "  ],"
        j = block.find("\n    A(", i + 1)
        k = block.find("\n  ],", i + 1)
        cut = (j if j != -1 and j < k else k) + 1
        block = block[:cut] + code + block[cut:]
    else:
        block = block[:i] + code + block[i:]
    open(path, 'w').write(s[:start] + block + s[end:])
    return True


for f, slug, anchor, code in PATCHES:
    print(slug, patch(f, slug, anchor, code))
for f, slug, anchor, code in APPEND_AFTER:
    print(slug, patch(f, slug, anchor, code, after=True))
