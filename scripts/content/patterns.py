"""Canonical interview patterns, the pattern of every NeetCode 150 problem, and one template page per pattern.

Writes:
  content/patterns/index.json            pattern list (id, name, group, related) + slug -> {primary, secondary}
  content/patterns/templates/<id>.json   template page: when / signals / skeleton (pseudo + Java) / traps / complexity

Run: python3 scripts/content/patterns.py
"""
import json, os, textwrap

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.join(ROOT, 'content', 'patterns')

GROUPS = ['Arrays & strings', 'Stacks', 'Searching', 'Linked lists', 'Trees', 'Heaps', 'Backtracking', 'Graphs', 'Dynamic programming', 'Greedy & intervals', 'Bits & math', 'Design']

# id: (name, group, related patterns that are easy to confuse with it: used as drill distractors)
PATTERNS = {
    'hashing': ('Hashing & counting', 'Arrays & strings', ['two-pointers', 'sliding-window', 'prefix-sums', 'design']),
    'two-pointers': ('Two pointers', 'Arrays & strings', ['sliding-window', 'binary-search', 'hashing', 'greedy']),
    'sliding-window': ('Sliding window', 'Arrays & strings', ['two-pointers', 'prefix-sums', 'hashing', 'monotonic-stack']),
    'prefix-sums': ('Prefix sums / products', 'Arrays & strings', ['sliding-window', 'two-pointers', 'dp-1d', 'hashing']),
    'stack': ('Stack', 'Stacks', ['monotonic-stack', 'backtracking', 'design', 'two-pointers']),
    'monotonic-stack': ('Monotonic stack / deque', 'Stacks', ['stack', 'sliding-window', 'two-pointers', 'heap-top-k']),
    'binary-search': ('Binary search', 'Searching', ['binary-search-answer', 'two-pointers', 'tree-dfs', 'hashing']),
    'binary-search-answer': ('Binary search on the answer', 'Searching', ['binary-search', 'greedy', 'dp-1d', 'two-pointers']),
    'fast-slow': ('Fast & slow / gap pointers', 'Linked lists', ['linked-list', 'two-pointers', 'hashing', 'binary-search']),
    'linked-list': ('Linked-list rewiring', 'Linked lists', ['fast-slow', 'two-pointers', 'stack', 'heap-top-k']),
    'tree-dfs': ('Tree DFS', 'Trees', ['tree-bfs', 'bst', 'backtracking', 'dp-1d']),
    'tree-bfs': ('Tree BFS (level order)', 'Trees', ['tree-dfs', 'graph-traversal', 'bst', 'heap-top-k']),
    'bst': ('BST property', 'Trees', ['tree-dfs', 'binary-search', 'tree-bfs', 'heap-top-k']),
    'trie': ('Trie', 'Trees', ['hashing', 'backtracking', 'tree-dfs', 'design']),
    'heap-top-k': ('Heap / top-k / k-way merge', 'Heaps', ['two-heaps', 'greedy', 'binary-search', 'monotonic-stack']),
    'two-heaps': ('Two heaps', 'Heaps', ['heap-top-k', 'bst', 'binary-search', 'design']),
    'backtracking': ('Backtracking', 'Backtracking', ['dp-1d', 'dp-2d', 'graph-traversal', 'greedy']),
    'graph-traversal': ('Graph BFS / DFS', 'Graphs', ['union-find', 'topo-sort', 'shortest-path', 'backtracking']),
    'topo-sort': ('Topological sort', 'Graphs', ['graph-traversal', 'union-find', 'shortest-path', 'dp-1d']),
    'union-find': ('Union-Find', 'Graphs', ['graph-traversal', 'topo-sort', 'mst', 'hashing']),
    'shortest-path': ('Shortest path (Dijkstra / Bellman-Ford)', 'Graphs', ['graph-traversal', 'mst', 'dp-2d', 'heap-top-k']),
    'mst': ('Minimum spanning tree', 'Graphs', ['shortest-path', 'union-find', 'greedy', 'graph-traversal']),
    'dp-1d': ('1-D dynamic programming', 'Dynamic programming', ['dp-2d', 'greedy', 'backtracking', 'prefix-sums']),
    'dp-2d': ('2-D dynamic programming', 'Dynamic programming', ['dp-1d', 'backtracking', 'graph-traversal', 'greedy']),
    'greedy': ('Greedy', 'Greedy & intervals', ['dp-1d', 'intervals', 'two-pointers', 'heap-top-k']),
    'intervals': ('Intervals (sort & sweep)', 'Greedy & intervals', ['greedy', 'heap-top-k', 'two-pointers', 'binary-search']),
    'bit-manipulation': ('Bit manipulation', 'Bits & math', ['math-matrix', 'hashing', 'dp-1d', 'two-pointers']),
    'math-matrix': ('Math & matrix simulation', 'Bits & math', ['bit-manipulation', 'two-pointers', 'hashing', 'graph-traversal']),
    'design': ('Data-structure design', 'Design', ['hashing', 'heap-top-k', 'linked-list', 'stack']),
}

# slug: primary or (primary, secondary)
MAP = {
    'contains-duplicate': 'hashing', 'valid-anagram': 'hashing', 'two-sum': 'hashing', 'group-anagrams': 'hashing',
    'top-k-frequent-elements': ('hashing', 'heap-top-k'), 'encode-and-decode-strings': 'hashing',
    'product-of-array-except-self': 'prefix-sums', 'valid-sudoku': 'hashing', 'longest-consecutive-sequence': 'hashing',
    'valid-palindrome': 'two-pointers', 'two-sum-ii-input-array-is-sorted': ('two-pointers', 'binary-search'),
    '3sum': 'two-pointers', 'container-with-most-water': ('two-pointers', 'greedy'), 'trapping-rain-water': ('two-pointers', 'prefix-sums'),
    'best-time-to-buy-and-sell-stock': ('sliding-window', 'greedy'), 'longest-substring-without-repeating-characters': 'sliding-window',
    'longest-repeating-character-replacement': 'sliding-window', 'permutation-in-string': ('sliding-window', 'hashing'),
    'minimum-window-substring': ('sliding-window', 'hashing'), 'sliding-window-maximum': ('monotonic-stack', 'sliding-window'),
    'valid-parentheses': 'stack', 'min-stack': ('stack', 'design'), 'evaluate-reverse-polish-notation': 'stack',
    'generate-parentheses': 'backtracking', 'daily-temperatures': 'monotonic-stack', 'car-fleet': 'monotonic-stack',
    'largest-rectangle-in-histogram': 'monotonic-stack',
    'binary-search': 'binary-search', 'search-a-2d-matrix': 'binary-search', 'koko-eating-bananas': 'binary-search-answer',
    'find-minimum-in-rotated-sorted-array': 'binary-search', 'search-in-rotated-sorted-array': 'binary-search',
    'time-based-key-value-store': ('binary-search', 'design'), 'median-of-two-sorted-arrays': 'binary-search',
    'reverse-linked-list': 'linked-list', 'merge-two-sorted-lists': 'linked-list', 'reorder-list': ('fast-slow', 'linked-list'),
    'remove-nth-node-from-end-of-list': ('fast-slow', 'linked-list'), 'copy-list-with-random-pointer': ('hashing', 'linked-list'),
    'add-two-numbers': 'linked-list', 'linked-list-cycle': 'fast-slow', 'find-the-duplicate-number': ('fast-slow', 'binary-search-answer'),
    'lru-cache': ('design', 'linked-list'), 'merge-k-sorted-lists': ('heap-top-k', 'linked-list'), 'reverse-nodes-in-k-group': 'linked-list',
    'invert-binary-tree': 'tree-dfs', 'maximum-depth-of-binary-tree': ('tree-dfs', 'tree-bfs'), 'diameter-of-binary-tree': 'tree-dfs',
    'balanced-binary-tree': 'tree-dfs', 'same-tree': 'tree-dfs', 'subtree-of-another-tree': 'tree-dfs',
    'lowest-common-ancestor-of-a-binary-search-tree': 'bst', 'binary-tree-level-order-traversal': 'tree-bfs',
    'binary-tree-right-side-view': ('tree-bfs', 'tree-dfs'), 'count-good-nodes-in-binary-tree': 'tree-dfs',
    'validate-binary-search-tree': ('bst', 'tree-dfs'), 'kth-smallest-element-in-a-bst': ('bst', 'tree-dfs'),
    'construct-binary-tree-from-preorder-and-inorder-traversal': ('tree-dfs', 'hashing'), 'binary-tree-maximum-path-sum': 'tree-dfs',
    'serialize-and-deserialize-binary-tree': ('tree-dfs', 'tree-bfs'),
    'implement-trie-prefix-tree': 'trie', 'design-add-and-search-words-data-structure': ('trie', 'backtracking'), 'word-search-ii': ('trie', 'backtracking'),
    'kth-largest-element-in-a-stream': ('heap-top-k', 'design'), 'last-stone-weight': 'heap-top-k', 'k-closest-points-to-origin': 'heap-top-k',
    'kth-largest-element-in-an-array': 'heap-top-k', 'task-scheduler': ('greedy', 'heap-top-k'), 'design-twitter': ('design', 'heap-top-k'),
    'find-median-from-data-stream': 'two-heaps',
    'subsets': 'backtracking', 'combination-sum': 'backtracking', 'permutations': 'backtracking', 'subsets-ii': 'backtracking',
    'combination-sum-ii': 'backtracking', 'word-search': ('backtracking', 'graph-traversal'), 'palindrome-partitioning': ('backtracking', 'dp-2d'),
    'letter-combinations-of-a-phone-number': 'backtracking', 'n-queens': 'backtracking',
    'number-of-islands': 'graph-traversal', 'clone-graph': ('graph-traversal', 'hashing'), 'max-area-of-island': 'graph-traversal',
    'pacific-atlantic-water-flow': 'graph-traversal', 'surrounded-regions': 'graph-traversal', 'rotting-oranges': 'graph-traversal',
    'walls-and-gates': 'graph-traversal', 'course-schedule': 'topo-sort', 'course-schedule-ii': 'topo-sort', 'redundant-connection': 'union-find',
    'number-of-connected-components-in-an-undirected-graph': ('union-find', 'graph-traversal'), 'graph-valid-tree': ('union-find', 'graph-traversal'),
    'word-ladder': 'graph-traversal',
    'reconstruct-itinerary': 'graph-traversal', 'min-cost-to-connect-all-points': 'mst', 'network-delay-time': 'shortest-path',
    'swim-in-rising-water': ('shortest-path', 'binary-search-answer'), 'alien-dictionary': 'topo-sort', 'cheapest-flights-within-k-stops': 'shortest-path',
    'climbing-stairs': 'dp-1d', 'min-cost-climbing-stairs': 'dp-1d', 'house-robber': 'dp-1d', 'house-robber-ii': 'dp-1d',
    'longest-palindromic-substring': ('two-pointers', 'dp-2d'), 'palindromic-substrings': ('two-pointers', 'dp-2d'), 'decode-ways': 'dp-1d',
    'coin-change': 'dp-1d', 'maximum-product-subarray': ('dp-1d', 'greedy'), 'word-break': 'dp-1d', 'longest-increasing-subsequence': ('dp-1d', 'binary-search'),
    'partition-equal-subset-sum': 'dp-1d',
    'unique-paths': 'dp-2d', 'longest-common-subsequence': 'dp-2d', 'best-time-to-buy-and-sell-stock-with-cooldown': 'dp-2d', 'coin-change-ii': 'dp-2d',
    'target-sum': ('dp-2d', 'backtracking'), 'interleaving-string': 'dp-2d', 'longest-increasing-path-in-a-matrix': ('dp-2d', 'graph-traversal'),
    'distinct-subsequences': 'dp-2d', 'edit-distance': 'dp-2d', 'burst-balloons': 'dp-2d', 'regular-expression-matching': 'dp-2d',
    'maximum-subarray': ('greedy', 'dp-1d'), 'jump-game': 'greedy', 'jump-game-ii': 'greedy', 'gas-station': 'greedy',
    'hand-of-straights': ('greedy', 'hashing'), 'merge-triplets-to-form-target-triplet': 'greedy', 'partition-labels': ('greedy', 'hashing'),
    'valid-parenthesis-string': 'greedy',
    'insert-interval': 'intervals', 'merge-intervals': 'intervals', 'non-overlapping-intervals': ('intervals', 'greedy'), 'meeting-rooms': 'intervals',
    'meeting-rooms-ii': ('intervals', 'heap-top-k'), 'minimum-interval-to-include-each-query': ('intervals', 'heap-top-k'),
    'rotate-image': 'math-matrix', 'spiral-matrix': 'math-matrix', 'set-matrix-zeroes': 'math-matrix', 'happy-number': ('math-matrix', 'fast-slow'),
    'plus-one': 'math-matrix', 'powx-n': 'math-matrix', 'multiply-strings': 'math-matrix', 'detect-squares': ('design', 'hashing'),
    'single-number': 'bit-manipulation', 'number-of-1-bits': 'bit-manipulation', 'counting-bits': ('bit-manipulation', 'dp-1d'),
    'reverse-bits': 'bit-manipulation', 'missing-number': ('bit-manipulation', 'math-matrix'), 'sum-of-two-integers': 'bit-manipulation',
    'reverse-integer': ('math-matrix', 'bit-manipulation'),
}


def T(id, when, signals, pseudo, java, traps, complexity):
    return {
        'id': id,
        'when': when,
        'signals': signals,
        'pseudocode': textwrap.dedent(pseudo).strip('\n').split('\n'),
        'java': textwrap.dedent(java).strip('\n'),
        'traps': traps,
        'complexity': complexity,
    }


TEMPLATES = [
    T('hashing',
      ['You need O(1) membership, lookups or counts while scanning once.', 'You are pairing each element with something you saw earlier (a complement, a duplicate, a group key).'],
      ['"contains duplicate", "anagram", "group by", "two numbers that add to"', 'Order of the input does not matter, only what has been seen', 'A brute force with a nested loop over pairs'],
      '''
      seen = map()
      for each x at index i:
        want = complement or key of x
        if want in seen: answer found (use seen[want])
        seen[key(x)] = i or count + 1''',
      '''
      int[] pairWithSum(int[] nums, int target) {
          Map<Integer, Integer> seen = new HashMap<>();
          for (int i = 0; i < nums.length; i++) {
              Integer j = seen.get(target - nums[i]);
              if (j != null) return new int[]{j, i};
              seen.put(nums[i], i);
          }
          return new int[0];
      }''',
      ['Check the map before inserting the current element, or an element pairs with itself.', 'Pick a key that is equal for everything in a group (sorted string, or a 26-count signature).', 'Counting maps: remove keys that drop to zero if you compare map sizes.'],
      'O(n) time, O(n) space'),
    T('two-pointers',
      ['The input is sorted (or sorting is fine) and you look for a pair or triple.', 'You compare or swap from both ends inwards, e.g. palindromes or container problems.'],
      ['"sorted array", "pair", "palindrome", "in place"', 'Moving one end can only improve or only worsen the quantity you track', 'A brute force over all pairs'],
      '''
      l = 0, r = n - 1
      while l < r:
        if pair (l, r) is the answer: record / return
        if current value too small: l += 1
        else: r -= 1''',
      '''
      int[] pairInSorted(int[] a, int target) {
          int l = 0, r = a.length - 1;
          while (l < r) {
              int sum = a[l] + a[r];
              if (sum == target) return new int[]{l, r};
              if (sum < target) l++;
              else r--;
          }
          return new int[0];
      }''',
      ['Skip duplicates after a match when the answer must be unique (3Sum).', 'Argue why discarding one end is safe; if you cannot, it is not two pointers.', 'For triples, fix one element and run two pointers on the rest.'],
      'O(n) per scan (O(n log n) with sorting), O(1) space'),
    T('sliding-window',
      ['You want the best contiguous subarray or substring under a condition.', 'Extending the window only makes the condition harder (or easier) to hold.'],
      ['"longest / shortest substring", "subarray with at most k", "contains all characters of"', 'Contiguous range plus a running count or set', 'A brute force over all (start, end) pairs'],
      '''
      l = 0, state = empty
      for r in 0..n-1:
        add a[r] to state
        while window [l..r] is invalid:
          remove a[l] from state; l += 1
        update answer with window [l..r]''',
      '''
      int longestWithoutRepeat(String s) {
          Map<Character, Integer> count = new HashMap<>();
          int best = 0, l = 0;
          for (int r = 0; r < s.length(); r++) {
              char c = s.charAt(r);
              count.merge(c, 1, Integer::sum);
              while (count.get(c) > 1) {
                  count.merge(s.charAt(l), -1, Integer::sum);
                  l++;
              }
              best = Math.max(best, r - l + 1);
          }
          return best;
      }''',
      ['Decide whether you update the answer after shrinking (longest valid) or while shrinking (shortest valid).', 'Fixed-size windows add one and drop one each step; no inner loop needed.', 'Negative numbers break "sum only grows" windows: use prefix sums instead.'],
      'O(n) time, O(alphabet) space'),
    T('prefix-sums',
      ['You need sums or products over many ranges, or "everything except me".', 'A value at i depends on everything to its left and/or right.'],
      ['"range sum", "product except self", "subarray sum equals k"', 'Left-to-right and right-to-left passes', 'Answers that combine a prefix and a suffix'],
      '''
      pre[0] = identity
      for i in 0..n-1: pre[i+1] = pre[i] (op) a[i]
      range(l, r) = pre[r+1] (inverse op) pre[l]
      or: left pass fills out[i], right pass multiplies in the suffix''',
      '''
      int[] productExceptSelf(int[] a) {
          int n = a.length;
          int[] out = new int[n];
          out[0] = 1;
          for (int i = 1; i < n; i++) out[i] = out[i - 1] * a[i - 1];
          int suffix = 1;
          for (int i = n - 1; i >= 0; i--) {
              out[i] *= suffix;
              suffix *= a[i];
          }
          return out;
      }''',
      ['Use an array of size n + 1 so range(l, r) needs no special case at 0.', 'Subarray-sum-equals-k needs a map of prefix counts, seeded with {0: 1}.', 'Watch overflow: use long for sums of large values.'],
      'O(n) time, O(n) or O(1) extra space'),
    T('stack',
      ['Things open and must close in reverse order (brackets, tags, function calls).', 'You evaluate an expression or undo the most recent item.'],
      ['"valid parentheses", "evaluate expression", "most recent", "undo"', 'Nested structure', 'Processing tokens left to right'],
      '''
      st = empty stack
      for token t:
        if t opens / is an operand: push t
        else: top = pop(); combine or check it with t
      valid if the stack ends in the expected state''',
      '''
      boolean balanced(String s) {
          Deque<Character> st = new ArrayDeque<>();
          for (char c : s.toCharArray()) {
              if (c == '(' || c == '[' || c == '{') st.push(c);
              else {
                  if (st.isEmpty()) return false;
                  char open = st.pop();
                  if ((c == ')' && open != '(') || (c == ']' && open != '[') || (c == '}' && open != '{')) return false;
              }
          }
          return st.isEmpty();
      }''',
      ['Check for an empty stack before popping.', 'At the end the stack must be empty (unclosed openers).', 'Operand order matters for minus and divide: second pop is the left operand.'],
      'O(n) time, O(n) space'),
    T('monotonic-stack',
      ['For each element you need the next (or previous) greater / smaller element.', 'A sliding window maximum or minimum.'],
      ['"next warmer day", "next greater", "largest rectangle", "window maximum"', 'Answer for i is decided by the first element that beats it', 'A brute force that scans right from every index'],
      '''
      st = stack of indices with values kept increasing (or decreasing)
      for i in 0..n-1:
        while st not empty and a[i] beats a[st.top]:
          j = pop(); answer for j is decided by i
        push i
      indices left on the stack have no answer''',
      '''
      int[] nextGreaterDistance(int[] a) {
          int[] res = new int[a.length];
          Deque<Integer> st = new ArrayDeque<>();
          for (int i = 0; i < a.length; i++) {
              while (!st.isEmpty() && a[i] > a[st.peek()]) {
                  int j = st.pop();
                  res[j] = i - j;
              }
              st.push(i);
          }
          return res;
      }''',
      ['Store indices, not values, so you can measure distances.', 'Strict vs non-strict comparison decides how equal values are handled.', 'For window max, also drop indices that fall out of the window from the front (use a deque).'],
      'O(n) time (each index pushed and popped once), O(n) space'),
    T('binary-search',
      ['The input is sorted, or sorted in pieces (rotated), and you need O(log n).', 'You can decide which half holds the answer from one comparison.'],
      ['"sorted", "rotated", "O(log n)", "find the position / minimum"', 'Monotonic condition over indices', 'A 2-D matrix whose rows continue one another'],
      '''
      lo = 0, hi = n - 1
      while lo <= hi:
        mid = lo + (hi - lo) / 2
        if a[mid] == target: return mid
        if target is in the left part: hi = mid - 1
        else: lo = mid + 1
      return not found (lo is the insertion point)''',
      '''
      int search(int[] a, int target) {
          int lo = 0, hi = a.length - 1;
          while (lo <= hi) {
              int mid = lo + (hi - lo) / 2;
              if (a[mid] == target) return mid;
              if (a[mid] < target) lo = mid + 1;
              else hi = mid - 1;
          }
          return -1;
      }''',
      ['mid = lo + (hi - lo) / 2 avoids overflow.', 'Pick one loop form (lo <= hi or lo < hi) and keep the updates consistent with it, or you loop forever.', 'In rotated arrays, first find which half is sorted, then check whether the target lies inside it.'],
      'O(log n) time, O(1) space'),
    T('binary-search-answer',
      ['The question asks for the minimum (or maximum) value that makes something feasible.', 'Checking one candidate is easy, and feasibility is monotonic in the candidate.'],
      ['"minimum speed / capacity / days such that", "smallest maximum"', 'A large numeric range for the answer', 'A greedy feasibility check in O(n)'],
      '''
      lo = smallest possible answer, hi = largest possible answer
      while lo < hi:
        mid = lo + (hi - lo) / 2
        if feasible(mid): hi = mid      // mid works, try smaller
        else: lo = mid + 1
      return lo''',
      '''
      int minRate(int[] piles, int hours) {
          int lo = 1, hi = 1;
          for (int p : piles) hi = Math.max(hi, p);
          while (lo < hi) {
              int mid = lo + (hi - lo) / 2;
              long need = 0;
              for (int p : piles) need += (p + mid - 1) / mid;
              if (need <= hours) hi = mid;
              else lo = mid + 1;
          }
          return lo;
      }''',
      ['Set hi to a value that is definitely feasible.', 'Use long for totals inside the feasibility check.', 'Ceiling division: (p + k - 1) / k.'],
      'O(n log range) time, O(1) space'),
    T('fast-slow',
      ['Detecting a cycle, or finding the middle / k-th from the end of a list in one pass.', 'A sequence that eventually repeats (like happy numbers or index jumps).'],
      ['"cycle", "middle of the list", "n-th node from the end", "duplicate in 1..n with O(1) space"', 'Linked structure or function that maps a value to the next', 'O(1) extra space required'],
      '''
      slow = head, fast = head
      while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow == fast: cycle found
      // middle: slow when the loop ends
      // gap: move fast k steps first, then both one step until fast hits the end''',
      '''
      boolean hasCycle(ListNode head) {
          ListNode slow = head, fast = head;
          while (fast != null && fast.next != null) {
              slow = slow.next;
              fast = fast.next.next;
              if (slow == fast) return true;
          }
          return false;
      }''',
      ['Check fast and fast.next before stepping twice.', 'Cycle start: after they meet, reset one pointer to the head and step both by one.', 'For removing the k-th from the end, start from a dummy node so removing the head works.'],
      'O(n) time, O(1) space'),
    T('linked-list',
      ['You reverse, merge, split or reorder nodes in place.', 'Arithmetic on numbers stored as lists.'],
      ['"reverse", "merge two sorted lists", "reorder", "in groups of k"', 'Pointers must be rewired without losing the rest of the list'],
      '''
      dummy = new node, tail = dummy
      // reverse: prev = null; while cur: next = cur.next; cur.next = prev; prev = cur; cur = next
      // merge: attach the smaller head to tail, advance it, repeat; attach the leftover
      return dummy.next''',
      '''
      ListNode reverse(ListNode head) {
          ListNode prev = null, cur = head;
          while (cur != null) {
              ListNode next = cur.next;
              cur.next = prev;
              prev = cur;
              cur = next;
          }
          return prev;
      }''',
      ['Save next before you overwrite cur.next.', 'A dummy head removes special cases for the first node.', 'Draw three nodes and step through the pointer changes before coding.'],
      'O(n) time, O(1) space'),
    T('tree-dfs',
      ['The answer for a node combines answers from its children (height, sums, validity).', 'You need a global best over all paths while returning a local value up.'],
      ['"binary tree", "depth", "diameter", "path sum", "same / subtree", "invert"', 'Recursive structure: solve left, solve right, combine'],
      '''
      dfs(node):
        if node is null: return base value
        left = dfs(node.left)
        right = dfs(node.right)
        update a global answer with (left, right, node) if needed
        return value for the parent''',
      '''
      int best = 0;

      int height(TreeNode node) {
          if (node == null) return 0;
          int l = height(node.left), r = height(node.right);
          best = Math.max(best, l + r);
          return 1 + Math.max(l, r);
      }''',
      ['Decide what dfs returns to the parent vs what it records globally; they often differ (diameter, max path sum).', 'Pass state down (max so far, bounds) as parameters when the answer depends on ancestors.', 'Very deep trees can overflow the call stack; iterative DFS with a stack avoids it.'],
      'O(n) time, O(h) space'),
    T('tree-bfs',
      ['You need the tree level by level (each depth separately, right side view, zigzag).', 'Shortest number of edges from the root.'],
      ['"level order", "each level", "right side view", "minimum depth"'],
      '''
      q = queue([root])
      while q not empty:
        size = len(q)
        repeat size times:
          node = q.pop(); process node
          push its non-null children
        finish this level''',
      '''
      List<List<Integer>> levels(TreeNode root) {
          List<List<Integer>> res = new ArrayList<>();
          Deque<TreeNode> q = new ArrayDeque<>();
          if (root != null) q.add(root);
          while (!q.isEmpty()) {
              List<Integer> level = new ArrayList<>();
              for (int k = q.size(); k > 0; k--) {
                  TreeNode n = q.poll();
                  level.add(n.val);
                  if (n.left != null) q.add(n.left);
                  if (n.right != null) q.add(n.right);
              }
              res.add(level);
          }
          return res;
      }''',
      ['Read the queue size before the inner loop; it changes as you add children.', 'Do not add null children (ArrayDeque rejects null).'],
      'O(n) time, O(width) space'),
    T('bst',
      ['The tree is a binary search tree and you can discard a whole subtree by comparing values.', 'You need sorted order (in-order traversal) or bounds for validity.'],
      ['"binary search tree", "k-th smallest", "valid BST", "lowest common ancestor in a BST"'],
      '''
      walk(node, lo, hi):          // validity
        if node null: true
        if not lo < node.val < hi: false
        return walk(left, lo, node.val) and walk(right, node.val, hi)
      // search / LCA: go left if both targets are smaller, right if both larger, else stop here''',
      '''
      boolean valid(TreeNode node, long lo, long hi) {
          if (node == null) return true;
          if (node.val <= lo || node.val >= hi) return false;
          return valid(node.left, lo, node.val) && valid(node.right, node.val, hi);
      }''',
      ['Comparing a node only with its children is not enough; carry bounds from all ancestors.', 'Use long bounds so Integer.MIN_VALUE / MAX_VALUE node values work.', 'In-order traversal of a BST yields sorted values.'],
      'O(h) for search, O(n) to validate'),
    T('trie',
      ['Many lookups by prefix, or searching many words at once in a grid.', 'Autocomplete, wildcard matching over a dictionary.'],
      ['"prefix", "starts with", "dictionary of words", "word search with many words"'],
      '''
      node = { children[26], isWord }
      insert(w): cur = root; for ch: create child if missing; cur = child; cur.isWord = true
      startsWith(p): walk p; false if a child is missing''',
      '''
      class TrieNode {
          TrieNode[] next = new TrieNode[26];
          boolean word;
      }

      void insert(TrieNode root, String w) {
          TrieNode cur = root;
          for (char c : w.toCharArray()) {
              if (cur.next[c - 'a'] == null) cur.next[c - 'a'] = new TrieNode();
              cur = cur.next[c - 'a'];
          }
          cur.word = true;
      }''',
      ['Mark the end of a word explicitly; a prefix is not a word.', 'For grid search with many words, walk the trie alongside the DFS and prune dead branches.', 'Use a map for children if the alphabet is large.'],
      'O(L) per operation, O(total characters) space'),
    T('heap-top-k',
      ['You need the k largest / smallest / closest, or the next smallest across k sorted lists.', 'You repeatedly take the best item while new items arrive.'],
      ['"k-th largest", "top k", "k closest", "merge k sorted", "stream"', 'n much larger than k'],
      '''
      heap = min-heap of size k   // for the k largest
      for x in items:
        push x
        if size > k: pop the smallest
      heap holds the k largest; its top is the k-th largest''',
      '''
      int kthLargest(int[] nums, int k) {
          PriorityQueue<Integer> heap = new PriorityQueue<>();
          for (int x : nums) {
              heap.add(x);
              if (heap.size() > k) heap.poll();
          }
          return heap.peek();
      }''',
      ['For the k largest keep a MIN-heap (and vice versa); the top is the one to evict.', 'Comparator subtraction can overflow; use Integer.compare.', 'For k-way merge, push (value, list index, position) and push the successor after each pop.'],
      'O(n log k) time, O(k) space'),
    T('two-heaps',
      ['You need the median (or a balance point) of a stream.', 'Split the data into a lower half and an upper half that you keep balanced.'],
      ['"median", "data stream", "balance two halves"'],
      '''
      low = max-heap, high = min-heap
      add(x): push x into low; move low.top to high
              if high is bigger than low: move high.top to low
      median: low.top if sizes differ, else average of the tops''',
      '''
      PriorityQueue<Integer> low = new PriorityQueue<>(Collections.reverseOrder());
      PriorityQueue<Integer> high = new PriorityQueue<>();

      void add(int x) {
          low.add(x);
          high.add(low.poll());
          if (high.size() > low.size()) low.add(high.poll());
      }

      double median() {
          return low.size() > high.size() ? low.peek() : (low.peek() + (long) high.peek()) / 2.0;
      }''',
      ['Always pass the new value through one heap before balancing, so the halves stay ordered.', 'Average as long or double to avoid overflow.'],
      'O(log n) per add, O(1) median'),
    T('backtracking',
      ['You must list all combinations, subsets, permutations or placements.', 'Choices are made one at a time and can be undone.'],
      ['"all possible", "generate every", "combinations / permutations / subsets", "N-Queens", "word search"', 'Small n (around 10–20)'],
      '''
      dfs(state):
        if state is complete: record a copy; return
        for each choice c available now:
          if c is not allowed: continue
          apply c
          dfs(next state)
          undo c''',
      '''
      void subsets(int[] nums, int i, List<Integer> cur, List<List<Integer>> out) {
          if (i == nums.length) {
              out.add(new ArrayList<>(cur));
              return;
          }
          cur.add(nums[i]);
          subsets(nums, i + 1, cur, out);
          cur.remove(cur.size() - 1);
          subsets(nums, i + 1, cur, out);
      }''',
      ['Add a copy of the current path, not the path itself.', 'Undo exactly what you applied.', 'Skip duplicates after sorting with i > start && a[i] == a[i - 1].', 'Prune as early as possible (sum already too big, square already used).'],
      'Exponential (e.g. O(n · 2^n) subsets, O(n · n!) permutations)'),
    T('graph-traversal',
      ['Connected regions on a grid, reachability, or shortest steps in an unweighted graph.', 'You flood from one or many sources.'],
      ['"islands", "regions", "rotting", "nearest gate", "clone graph", "fewest steps"', 'Grid cells with 4 neighbours, or an adjacency list'],
      '''
      bfs(sources):
        queue = sources; mark them seen
        while queue:
          cell = pop
          for each neighbour nb:
            if inside, passable and not seen: mark seen; push nb
      // count components: run bfs/dfs from every unseen node''',
      '''
      int islands(char[][] g) {
          int count = 0;
          int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
          for (int r = 0; r < g.length; r++)
              for (int c = 0; c < g[0].length; c++) {
                  if (g[r][c] != '1') continue;
                  count++;
                  Deque<int[]> q = new ArrayDeque<>();
                  q.add(new int[]{r, c});
                  g[r][c] = '0';
                  while (!q.isEmpty()) {
                      int[] cur = q.poll();
                      for (int[] d : dirs) {
                          int nr = cur[0] + d[0], nc = cur[1] + d[1];
                          if (nr < 0 || nc < 0 || nr >= g.length || nc >= g[0].length || g[nr][nc] != '1') continue;
                          g[nr][nc] = '0';
                          q.add(new int[]{nr, nc});
                      }
                  }
              }
          return count;
      }''',
      ['Mark nodes as seen when you push them, not when you pop them.', 'Multi-source BFS: put every source in the queue at distance 0.', 'Reverse the question when needed (flood from the ocean, from the border).'],
      'O(V + E) time, O(V) space'),
    T('topo-sort',
      ['Tasks have prerequisites and you need an order, or to know if one exists.', 'Detecting a cycle in a directed graph.'],
      ['"prerequisites", "course schedule", "build order", "alien dictionary"', 'Directed edges a must come before b'],
      '''
      build adjacency list and in-degree counts
      queue = nodes with in-degree 0
      while queue:
        u = pop; order.add(u)
        for v in adj[u]: in-degree[v] -= 1; if 0: push v
      cycle exists if order has fewer than n nodes''',
      '''
      int[] order(int n, int[][] edges) {
          List<List<Integer>> adj = new ArrayList<>();
          for (int i = 0; i < n; i++) adj.add(new ArrayList<>());
          int[] indeg = new int[n];
          for (int[] e : edges) {
              adj.get(e[0]).add(e[1]);
              indeg[e[1]]++;
          }
          Deque<Integer> q = new ArrayDeque<>();
          for (int i = 0; i < n; i++) if (indeg[i] == 0) q.add(i);
          int[] res = new int[n];
          int k = 0;
          while (!q.isEmpty()) {
              int u = q.poll();
              res[k++] = u;
              for (int v : adj.get(u)) if (--indeg[v] == 0) q.add(v);
          }
          return k == n ? res : new int[0];
      }''',
      ['Get the edge direction right: "b before a" means an edge b → a.', 'DFS alternative needs three colours (unseen, on path, done) to detect cycles.'],
      'O(V + E) time, O(V + E) space'),
    T('union-find',
      ['You merge groups and ask whether two items are already connected.', 'Counting components or finding the edge that creates a cycle in an undirected graph.'],
      ['"connected components", "redundant connection", "valid tree", "accounts merge"', 'Edges arrive one at a time'],
      '''
      parent[i] = i
      find(x): while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
      union(a, b): ra = find(a), rb = find(b); if equal: already connected
                   else attach the smaller tree under the larger''',
      '''
      int[] parent;

      int find(int x) {
          while (parent[x] != x) {
              parent[x] = parent[parent[x]];
              x = parent[x];
          }
          return x;
      }

      boolean union(int a, int b) {
          int ra = find(a), rb = find(b);
          if (ra == rb) return false;
          parent[ra] = rb;
          return true;
      }''',
      ['Path compression (and union by size or rank) keeps operations near O(1).', 'A union that returns false means the edge closes a cycle.', 'Components = n − number of successful unions.'],
      'Nearly O(1) per operation, O(n) space'),
    T('shortest-path',
      ['Weighted edges and you want the cheapest path from a source.', 'The cost of a path is a sum (or a max) of edge weights.'],
      ['"weighted", "minimum time / cost", "network delay", "cheapest within k stops"'],
      '''
      dist = ∞ everywhere; dist[src] = 0
      heap = [(0, src)]
      while heap:
        (d, u) = pop smallest
        if d > dist[u]: continue      // stale entry
        for (v, w) in adj[u]:
          if d + w < dist[v]: dist[v] = d + w; push (dist[v], v)
      // with a limit on edges: Bellman-Ford for k + 1 rounds on a copy''',
      '''
      int[] dijkstra(List<List<int[]>> adj, int src) {
          int[] dist = new int[adj.size()];
          Arrays.fill(dist, Integer.MAX_VALUE);
          dist[src] = 0;
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(a[0], b[0]));
          heap.add(new int[]{0, src});
          while (!heap.isEmpty()) {
              int[] top = heap.poll();
              int d = top[0], u = top[1];
              if (d > dist[u]) continue;
              for (int[] e : adj.get(u)) {
                  int v = e[0], w = e[1];
                  if (d + w < dist[v]) {
                      dist[v] = d + w;
                      heap.add(new int[]{dist[v], v});
                  }
              }
          }
          return dist;
      }''',
      ['Dijkstra needs non-negative weights.', 'Skip stale heap entries.', 'A limit on the number of edges breaks plain Dijkstra; use Bellman-Ford rounds or put the edge count in the state.'],
      'O((V + E) log V) with a heap'),
    T('mst',
      ['Connect all nodes with the minimum total edge cost.', 'Edges are all pairs of points (dense) or given explicitly.'],
      ['"connect all", "minimum cost to connect", "cable / road network"'],
      '''
      Prim: inTree = {start}; best[v] = cost(start, v)
      repeat n - 1 times:
        u = cheapest node not in the tree; add it; total += best[u]
        for v not in tree: best[v] = min(best[v], cost(u, v))
      Kruskal: sort edges; add each edge whose ends are in different sets''',
      '''
      int primDense(int[][] cost) {
          int n = cost.length, total = 0;
          boolean[] in = new boolean[n];
          int[] best = new int[n];
          Arrays.fill(best, Integer.MAX_VALUE);
          best[0] = 0;
          for (int k = 0; k < n; k++) {
              int u = -1;
              for (int v = 0; v < n; v++) if (!in[v] && (u == -1 || best[v] < best[u])) u = v;
              in[u] = true;
              total += best[u];
              for (int v = 0; v < n; v++) if (!in[v] && cost[u][v] < best[v]) best[v] = cost[u][v];
          }
          return total;
      }''',
      ['Dense graphs (all pairs): O(n²) Prim beats heap-based versions.', 'Kruskal needs Union-Find to skip edges that close a cycle.'],
      'O(n²) dense Prim, O(E log E) Kruskal'),
    T('dp-1d',
      ['The answer at position i depends on a few earlier positions (take / skip, last step).', 'Counting ways or the best value over a sequence where greedy fails.'],
      ['"number of ways", "minimum cost to reach", "maximum amount without adjacent", "can it be split"', 'Overlapping subproblems in a brute-force recursion'],
      '''
      dp[0..] = base cases
      for i in 1..n:
        dp[i] = best / sum over choices of (dp[previous state] + cost)
      return dp[n]
      // only the last two values used? keep two variables''',
      '''
      int rob(int[] houses) {
          int prev2 = 0, prev1 = 0;
          for (int x : houses) {
              int cur = Math.max(prev1, prev2 + x);
              prev2 = prev1;
              prev1 = cur;
          }
          return prev1;
      }''',
      ['Write the recursion first, then memoise, then turn it into a loop.', 'Define dp[i] in one sentence before coding (e.g. "best using the first i items").', 'Knapsack-style loops: iterate capacity downwards for 0/1, upwards for unlimited reuse.'],
      'Usually O(n) or O(n · k) time, O(1)–O(n) space'),
    T('dp-2d',
      ['State needs two indices: two strings, a grid, a range [l, r], or (position, capacity).', 'Edit distance, common subsequences, paths in a grid, interval splitting.'],
      ['"two strings", "subsequence", "grid paths", "edit distance", "interleave", "burst / split an interval"'],
      '''
      dp = (m + 1) x (n + 1) table with base row and column
      for i in 1..m:
        for j in 1..n:
          if match(i, j): dp[i][j] = dp[i-1][j-1] + gain
          else: dp[i][j] = best of the neighbours (up, left, diagonal)
      return dp[m][n]''',
      '''
      int lcs(String a, String b) {
          int m = a.length(), n = b.length();
          int[][] dp = new int[m + 1][n + 1];
          for (int i = 1; i <= m; i++)
              for (int j = 1; j <= n; j++)
                  dp[i][j] = a.charAt(i - 1) == b.charAt(j - 1)
                          ? dp[i - 1][j - 1] + 1
                          : Math.max(dp[i - 1][j], dp[i][j - 1]);
          return dp[m][n];
      }''',
      ['Pad with an extra row and column for empty prefixes.', 'Fill order must respect dependencies (interval DP: by increasing length).', 'Row i only needs row i − 1: two rows are enough.'],
      'O(m · n) time, O(m · n) or O(n) space'),
    T('greedy',
      ['A locally best choice never needs to be undone, and you can argue why.', 'Reachability, scheduling, or "minimum number of" with a clear ordering.'],
      ['"can you reach", "minimum jumps", "gas station", "partition into", "maximum subarray"', 'Sorting by one key makes the choice obvious'],
      '''
      sort if an order makes the choice obvious
      state = best so far
      for each item:
        make the locally best choice
        update state; fail fast if impossible''',
      '''
      boolean canReachEnd(int[] jump) {
          int reach = 0;
          for (int i = 0; i < jump.length; i++) {
              if (i > reach) return false;
              reach = Math.max(reach, i + jump[i]);
          }
          return true;
      }''',
      ['Test the greedy idea on a small counter-example before trusting it.', 'If the choice can be wrong later, it is DP, not greedy.'],
      'Usually O(n) or O(n log n) with sorting'),
    T('intervals',
      ['Ranges [start, end] that may overlap: merge, insert, count overlaps, or rooms needed.'],
      ['"intervals", "meetings", "overlapping", "insert into sorted intervals"', 'Start and end times'],
      '''
      sort by start
      for each interval cur:
        if result is empty or cur.start > last.end: append cur
        else: last.end = max(last.end, cur.end)
      // rooms: sort starts and ends separately and sweep''',
      '''
      int[][] merge(int[][] iv) {
          Arrays.sort(iv, (a, b) -> Integer.compare(a[0], b[0]));
          List<int[]> res = new ArrayList<>();
          for (int[] cur : iv) {
              if (res.isEmpty() || cur[0] > res.get(res.size() - 1)[1]) res.add(new int[]{cur[0], cur[1]});
              else res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], cur[1]);
          }
          return res.toArray(new int[0][]);
      }''',
      ['Decide whether touching intervals ([1,2] and [2,3]) overlap.', 'Keep max(end) when merging; a long interval can swallow later ones.', 'To keep the most non-overlapping intervals, sort by END.'],
      'O(n log n) time'),
    T('bit-manipulation',
      ['Pairs cancel out (XOR), counting set bits, or arithmetic without + and −.'],
      ['"appears twice except one", "number of 1 bits", "reverse bits", "missing number", "without using +"'],
      '''
      x ^ x = 0, x ^ 0 = x          // cancel pairs
      n & (n - 1) clears the lowest set bit
      (n >> i) & 1 reads bit i
      sum without +: repeat (a ^ b, (a & b) << 1) until the carry is 0''',
      '''
      int countBits(int n) {
          int count = 0;
          while (n != 0) {
              n &= n - 1;
              count++;
          }
          return count;
      }''',
      ['In Java use >>> to shift without dragging the sign bit.', 'Mask to 32 bits in languages with big integers.'],
      'O(1) per word (O(bits))'),
    T('math-matrix',
      ['Digit manipulation, number theory, or walking a matrix in a fixed pattern.', 'In-place matrix changes (rotate, spiral, mark rows/columns).'],
      ['"rotate the matrix in place", "spiral order", "digits", "overflow", "power"'],
      '''
      rotate 90° clockwise: transpose, then reverse each row
      spiral: keep top, bottom, left, right bounds and shrink after each side
      digits: d = x % 10; x /= 10; check overflow before res * 10 + d''',
      '''
      void rotate(int[][] m) {
          int n = m.length;
          for (int i = 0; i < n; i++)
              for (int j = i + 1; j < n; j++) {
                  int t = m[i][j];
                  m[i][j] = m[j][i];
                  m[j][i] = t;
              }
          for (int[] row : m)
              for (int l = 0, r = n - 1; l < r; l++, r--) {
                  int t = row[l];
                  row[l] = row[r];
                  row[r] = t;
              }
      }''',
      ['Check overflow before multiplying by 10.', 'Spiral: re-check the bounds before the bottom and left passes.', 'Fast power halves the exponent: x^n = (x^2)^(n/2) for even n, x · (x^2)^((n−1)/2) for odd n; negative n means 1 / x^(−n) (use a long for n).'],
      'O(n²) for matrices, O(log n) for fast power'),
    T('design',
      ['Build a class whose operations must all hit a target complexity (often O(1) or O(log n)).', 'Combine two structures so each covers the other\'s weakness.'],
      ['"design", "implement a class", "O(1) get and put", "least recently used", "timestamps"'],
      '''
      pick a structure per operation's need:
        O(1) lookup -> hash map
        O(1) order changes -> doubly linked list
        min / max fast -> heap or a second stack
        sorted by time -> list per key + binary search
      keep them consistent on every write''',
      '''
      class LruSketch {
          private final int cap;
          private final LinkedHashMap<Integer, Integer> map = new LinkedHashMap<>(16, 0.75f, true);

          LruSketch(int cap) { this.cap = cap; }

          int get(int k) { return map.getOrDefault(k, -1); }

          void put(int k, int v) {
              map.put(k, v);
              if (map.size() > cap) map.remove(map.keySet().iterator().next());
          }
      }''',
      ['Every write must update all structures together.', 'Interviewers often want the hand-built version (map + doubly linked list), not the library shortcut.'],
      'Per operation target, usually O(1) or O(log n)'),
]


def main():
    from collections import Counter
    os.makedirs(os.path.join(OUT, 'templates'), exist_ok=True)
    catalog = json.load(open(os.path.join(ROOT, 'content', 'neetcode150', 'catalog.json')))
    slugs = [p['slug'] for p in catalog['problems']]
    assert set(MAP) == set(slugs), (set(slugs) - set(MAP), set(MAP) - set(slugs))
    mapping = {}
    for s in slugs:
        v = MAP[s]
        prim, sec = (v, None) if isinstance(v, str) else v
        assert prim in PATTERNS and (sec is None or sec in PATTERNS), s
        mapping[s] = {'primary': prim, **({'secondary': sec} if sec else {})}
    ids = list(PATTERNS)
    for pid, (_, group, related) in PATTERNS.items():
        assert group in GROUPS, pid
        for r in related:
            assert r in PATTERNS and r != pid, (pid, r)
    tids = [t['id'] for t in TEMPLATES]
    assert sorted(tids) == sorted(ids), set(ids) ^ set(tids)
    counts = Counter(m['primary'] for m in mapping.values())
    index = {
        'groups': GROUPS,
        'patterns': [{'id': pid, 'name': n, 'group': g, 'related': r, 'count': counts.get(pid, 0)} for pid, (n, g, r) in PATTERNS.items()],
        'map': mapping,
    }
    json.dump(index, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
    for t in TEMPLATES:
        json.dump(t, open(os.path.join(OUT, 'templates', f"{t['id']}.json"), 'w'), indent=1)
    print(len(ids), 'patterns;', ', '.join(f'{k} {v}' for k, v in counts.most_common()))


if __name__ == '__main__':
    main()
