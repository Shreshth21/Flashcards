from lib import A, P

S = 'added'

P('invert-binary-tree', ['tree', 'dfs', 'bfs'],
  """Given the root of a binary tree, mirror it (swap every node's left and right children) and return the root.""",
  [('root = [4,2,7,1,3,6,9]', '[4,7,2,9,6,3,1]'), ('root = []', '[]')],
  ['0 ≤ nodes ≤ 100'],
  ['Tree DFS'], 'Every node just swaps its two children; do it for all nodes in any traversal order.',
  [
    A('BFS with a queue', 'Visit nodes level by level and swap children of each.', 'O(n)', 'O(w) queue', '''
      queue = [root]
      while queue: node = pop; if node: swap(node.left, node.right); push children''', '''
      public TreeNode invertTree(TreeNode root) {
          Deque<TreeNode> q = new ArrayDeque<>();
          if (root != null) q.add(root);
          while (!q.isEmpty()) {
              TreeNode n = q.poll();
              TreeNode t = n.left; n.left = n.right; n.right = t;
              if (n.left != null) q.add(n.left);
              if (n.right != null) q.add(n.right);
          }
          return root;
      }''', source=S),
    A('Recursive DFS', 'Invert both subtrees first, then swap them (post-order).', 'O(n)', 'O(h)', '''
      invert(node):
        if node is null: return null
        left = invert(node.left)
        right = invert(node.right)
        node.left = right; node.right = left
        return node''', '''
      public TreeNode invertTree(TreeNode root) {
          if (root == null) return null;
          TreeNode t = root.left;
          root.left = invertTree(root.right);
          root.right = invertTree(t);
          return root;
      }''', source=S, optimal=True),
  ],
  [])

P('maximum-depth-of-binary-tree', ['tree', 'dfs', 'bfs'],
  """Return the maximum depth of a binary tree: the number of nodes on the longest path from the root down to a leaf.""",
  [('root = [3,9,20,null,null,15,7]', '3'), ('root = [1,null,2]', '2')],
  ['0 ≤ nodes ≤ 10⁴'],
  ['Tree DFS'], 'Depth of a node = 1 + max(depth of left, depth of right); an empty tree has depth 0.',
  [
    A('BFS level count', 'Count how many levels a level-order traversal goes through.', 'O(n)', 'O(w)', '''
      depth = 0; queue = [root]
      while queue: process one whole level; depth++''', '''
      public int maxDepth(TreeNode root) {
          if (root == null) return 0;
          Deque<TreeNode> q = new ArrayDeque<>(List.of(root));
          int depth = 0;
          while (!q.isEmpty()) {
              for (int i = q.size(); i > 0; i--) {
                  TreeNode n = q.poll();
                  if (n.left != null) q.add(n.left);
                  if (n.right != null) q.add(n.right);
              }
              depth++;
          }
          return depth;
      }''', source=S),
    A('Iterative DFS with a stack', 'Push (node, depth) pairs; track the largest depth popped.', 'O(n)', 'O(h)', '''
      stack = [(root, 1)]; best = 0
      while stack: (n, d) = pop(); if n: best = max(best, d); push (n.left, d+1), (n.right, d+1)''', '''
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
      }''', source=S),
    A('Recursive DFS', 'Return 0 for null, else 1 + max of the children.', 'O(n)', 'O(h)', '''
      depth(node) = node null ? 0 : 1 + max(depth(left), depth(right))''', '''
      public int maxDepth(TreeNode root) {
          if (root == null) return 0;
          return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
      }''', source=S, optimal=True),
  ],
  ['h can be n for a skewed tree, so recursion depth is O(n) worst case.'])

P('diameter-of-binary-tree', ['tree', 'dfs'],
  """Return the diameter of a binary tree: the number of edges on the longest path between any two nodes (the path need not pass through the root).""",
  [('root = [1,2,3,4,5]', '3', 'Path 4 → 2 → 1 → 3.'), ('root = [1,2]', '1')],
  ['1 ≤ nodes ≤ 10⁴'],
  ['Tree DFS (height + global answer)'], 'The longest path through a node = height(left) + height(right). Compute heights bottom-up and update a global maximum at every node.',
  [
    A('Height from every node', 'For each node, compute left and right heights separately (each call is O(n)).', 'O(n²)', 'O(h)', '''
      diameter(node) = max(height(L) + height(R), diameter(L), diameter(R))''', '''
      public int diameterOfBinaryTree(TreeNode root) {
          if (root == null) return 0;
          int through = height(root.left) + height(root.right);
          return Math.max(through, Math.max(diameterOfBinaryTree(root.left), diameterOfBinaryTree(root.right)));
      }

      private int height(TreeNode n) {
          return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
      }''', source=S),
    A('One DFS returning height', 'dfs returns the height; on the way it updates best = max(best, left + right).', 'O(n)', 'O(h)', '''
      best = 0
      dfs(node):
        if null: return 0
        l = dfs(left); r = dfs(right)
        best = max(best, l + r)
        return 1 + max(l, r)''', '''
      private int best = 0;

      public int diameterOfBinaryTree(TreeNode root) {
          dfs(root);
          return best;
      }

      private int dfs(TreeNode n) {
          if (n == null) return 0;
          int l = dfs(n.left), r = dfs(n.right);
          best = Math.max(best, l + r);
          return 1 + Math.max(l, r);
      }''', source=S, optimal=True),
  ],
  [])

P('balanced-binary-tree', ['tree', 'dfs'],
  """Return true if the binary tree is height-balanced: at every node, the heights of the left and right subtrees differ by at most 1.""",
  [('root = [3,9,20,null,null,15,7]', 'true'), ('root = [1,2,2,3,3,null,null,4,4]', 'false')],
  ['0 ≤ nodes ≤ 5000'],
  ['Tree DFS'], 'Compute heights bottom-up and return −1 as soon as any subtree is unbalanced, so each node is visited once.',
  [
    A('Top-down', 'At each node, compute both heights and recurse into children.', 'O(n²)', 'O(h)', '''
      balanced(node) = |height(L) - height(R)| <= 1 and balanced(L) and balanced(R)''', '''
      public boolean isBalanced(TreeNode root) {
          if (root == null) return true;
          return Math.abs(height(root.left) - height(root.right)) <= 1
              && isBalanced(root.left) && isBalanced(root.right);
      }

      private int height(TreeNode n) {
          return n == null ? 0 : 1 + Math.max(height(n.left), height(n.right));
      }''', source=S),
    A('Bottom-up with −1 sentinel', 'dfs returns the height, or −1 if the subtree is unbalanced; propagate −1 upward immediately.', 'O(n)', 'O(h)', '''
      dfs(node):
        if null: return 0
        l = dfs(left); if l == -1: return -1
        r = dfs(right); if r == -1: return -1
        if |l - r| > 1: return -1
        return 1 + max(l, r)
      return dfs(root) != -1''', '''
      public boolean isBalanced(TreeNode root) {
          return dfs(root) != -1;
      }

      private int dfs(TreeNode n) {
          if (n == null) return 0;
          int l = dfs(n.left);
          if (l == -1) return -1;
          int r = dfs(n.right);
          if (r == -1 || Math.abs(l - r) > 1) return -1;
          return 1 + Math.max(l, r);
      }''', source=S, optimal=True),
  ],
  [])

P('same-tree', ['tree', 'dfs'],
  """Given the roots of two binary trees, return true if they have the same structure and the same values at every node.""",
  [('p = [1,2,3], q = [1,2,3]', 'true'), ('p = [1,2], q = [1,null,2]', 'false')],
  ['0 ≤ nodes ≤ 100'],
  ['Tree DFS'], 'Two trees are equal if their roots match and their left subtrees and right subtrees are equal.',
  [
    A('Iterative with a queue', 'Push pairs (p, q); pop a pair, compare, and push their left pair and right pair.', 'O(n)', 'O(w)', '''
      queue = [(p, q)]
      while queue:
        (a, b) = pop()
        if a null and b null: continue
        if a null or b null or a.val != b.val: return false
        push (a.left, b.left), (a.right, b.right)
      return true''', '''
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
      }''', source=S),
    A('Recursive comparison', 'Both null → true; one null or values differ → false; otherwise compare children.', 'O(n)', 'O(h)', '''
      same(p, q):
        if p null and q null: return true
        if p null or q null or p.val != q.val: return false
        return same(p.left, q.left) and same(p.right, q.right)''', '''
      public boolean isSameTree(TreeNode p, TreeNode q) {
          if (p == null && q == null) return true;
          if (p == null || q == null || p.val != q.val) return false;
          return isSameTree(p.left, q.left) && isSameTree(p.right, q.right);
      }''', source=S, optimal=True),
  ],
  [])

P('subtree-of-another-tree', ['tree', 'dfs'],
  """Given the roots of trees root and subRoot, return true if root contains a node whose whole subtree is identical to subRoot.""",
  [('root = [3,4,5,1,2], subRoot = [4,1,2]', 'true'), ('root = [3,4,5,1,2,null,null,null,null,0], subRoot = [4,1,2]', 'false', 'The 4-subtree has an extra 0.')],
  ['1 ≤ nodes in root ≤ 2000', '1 ≤ nodes in subRoot ≤ 1000'],
  ['Tree DFS', 'Same Tree'], 'At every node of root, run Same Tree against subRoot.',
  [
    A('Same Tree at every node', 'For each node of root, check isSameTree(node, subRoot).', 'O(m · n)', 'O(h)', '''
      isSubtree(root, sub):
        if root null: return false
        if same(root, sub): return true
        return isSubtree(root.left, sub) or isSubtree(root.right, sub)''', '''
      public boolean isSubtree(TreeNode root, TreeNode subRoot) {
          if (root == null) return false;
          if (same(root, subRoot)) return true;
          return isSubtree(root.left, subRoot) || isSubtree(root.right, subRoot);
      }

      private boolean same(TreeNode a, TreeNode b) {
          if (a == null && b == null) return true;
          if (a == null || b == null || a.val != b.val) return false;
          return same(a.left, b.left) && same(a.right, b.right);
      }''', source=S, optimal=True),
    A('Serialize + substring search', 'Serialize both trees with null markers and delimiters (e.g. ",4,1,#,#,2,#,#"), then check whether one string contains the other (KMP gives O(m + n)).', 'O(m + n) with KMP', 'O(m + n)', '''
      s = serialize(root); t = serialize(subRoot)
      return s contains t''', '''
      public boolean isSubtree(TreeNode root, TreeNode subRoot) {
          return serialize(root).contains(serialize(subRoot));
      }

      private String serialize(TreeNode n) {
          if (n == null) return ",#";
          return "," + n.val + serialize(n.left) + serialize(n.right);
      }''', source=S),
  ],
  ['Leading delimiter matters: without it, value 2 would match inside 12.', 'Include null markers, or different shapes serialize identically.'])

P('lowest-common-ancestor-of-a-binary-search-tree', ['tree', 'bst'],
  """Given a binary search tree and two of its nodes p and q, return their lowest common ancestor: the deepest node that has both as descendants (a node counts as its own descendant).""",
  [('root = [6,2,8,0,4,7,9,null,null,3,5], p = 2, q = 8', '6'), ('same tree, p = 2, q = 4', '2')],
  ['2 ≤ nodes ≤ 10⁵', 'All values unique; p and q exist'],
  ['BST property'], 'If both values are smaller than the current node, go left; if both bigger, go right; otherwise the paths split here, so this is the LCA.',
  [
    A('Any binary tree (post-order)', 'Ignores the BST order, so it also works on a plain binary tree (LeetCode 236). Search both subtrees; if p and q turn up on different sides, this node is the LCA, otherwise pass up whichever side found something.', 'O(n)', 'O(h)', '''
      lca(node):
        if node is null or node == p or node == q: return node
        left = lca(node.left)
        right = lca(node.right)
        if left and right: return node
        return left if left else right''', '''
      public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
          if (root == null || root == p || root == q) return root;
          TreeNode left = lowestCommonAncestor(root.left, p, q);
          TreeNode right = lowestCommonAncestor(root.right, p, q);
          if (left != null && right != null) return root;
          return left != null ? left : right;
      }''', source=S),
    A('Recursive', 'Same rule, written recursively.', 'O(h)', 'O(h)', '''
      lca(node):
        if p, q both < node: return lca(node.left)
        if p, q both > node: return lca(node.right)
        return node''', '''
      public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
          if (p.val < root.val && q.val < root.val) return lowestCommonAncestor(root.left, p, q);
          if (p.val > root.val && q.val > root.val) return lowestCommonAncestor(root.right, p, q);
          return root;
      }''', source=S),
    A('Iterative walk', 'Walk down from the root using the BST rule until p and q split.', 'O(h)', 'O(1)', '''
      node = root
      while true:
        if p < node and q < node: node = node.left
        else if p > node and q > node: node = node.right
        else: return node''', '''
      public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
          TreeNode n = root;
          while (true) {
              if (p.val < n.val && q.val < n.val) n = n.left;
              else if (p.val > n.val && q.val > n.val) n = n.right;
              else return n;
          }
      }''', source=S, optimal=True),
  ],
  ['The BST rule only works on a BST; on a plain binary tree use the post-order version, which checks both subtrees.'])

P('binary-tree-level-order-traversal', ['tree', 'bfs'],
  """Return the values of a binary tree level by level, left to right, as a list of lists.""",
  [('root = [3,9,20,null,null,15,7]', '[[3],[9,20],[15,7]]'), ('root = []', '[]')],
  ['0 ≤ nodes ≤ 2000'],
  ['BFS'], 'Use a queue; at the start of each level, its size is exactly the number of nodes on that level.',
  [
    A('DFS with depth', 'Pre-order DFS; append each value to res[depth], creating the list when a new depth is reached.', 'O(n)', 'O(h)', '''
      dfs(node, d):
        if null: return
        if d == len(res): res.add([])
        res[d].add(node.val)
        dfs(left, d+1); dfs(right, d+1)''', '''
      public List<List<Integer>> levelOrder(TreeNode root) {
          List<List<Integer>> res = new ArrayList<>();
          dfs(root, 0, res);
          return res;
      }

      private void dfs(TreeNode n, int d, List<List<Integer>> res) {
          if (n == null) return;
          if (d == res.size()) res.add(new ArrayList<>());
          res.get(d).add(n.val);
          dfs(n.left, d + 1, res);
          dfs(n.right, d + 1, res);
      }''', source=S),
    A('BFS by levels', 'Queue from the root. For each level, pop size nodes, record their values, push their children.', 'O(n)', 'O(w)', '''
      queue = [root]
      while queue:
        level = []
        repeat queue.size times:
          n = pop; level.add(n.val); push n.left, n.right if present
        res.add(level)''', '''
      public List<List<Integer>> levelOrder(TreeNode root) {
          List<List<Integer>> res = new ArrayList<>();
          if (root == null) return res;
          Deque<TreeNode> q = new ArrayDeque<>();
          q.add(root);
          while (!q.isEmpty()) {
              List<Integer> level = new ArrayList<>();
              for (int i = q.size(); i > 0; i--) {
                  TreeNode n = q.poll();
                  level.add(n.val);
                  if (n.left != null) q.add(n.left);
                  if (n.right != null) q.add(n.right);
              }
              res.add(level);
          }
          return res;
      }''', source=S, optimal=True),
  ],
  [])

P('binary-tree-right-side-view', ['tree', 'bfs', 'dfs'],
  """Imagine standing on the right of a binary tree: return the values you can see from top to bottom (the rightmost node of each level).""",
  [('root = [1,2,3,null,5,null,4]', '[1,3,4]'), ('root = [1,2,3,4]', '[1,3,4]', '4 is visible on the left side because nothing is to its right.')],
  ['0 ≤ nodes ≤ 100'],
  ['BFS', 'DFS right-first'], 'The last node of each BFS level is visible. Or DFS visiting right before left: the first node you meet at each new depth is visible.',
  [
    A('BFS, take the last of each level', 'Level-order traversal; record the last node popped in each level.', 'O(n)', 'O(w)', '''
      for each level in BFS: res.add(last node of the level)''', '''
      public List<Integer> rightSideView(TreeNode root) {
          List<Integer> res = new ArrayList<>();
          if (root == null) return res;
          Deque<TreeNode> q = new ArrayDeque<>(List.of(root));
          while (!q.isEmpty()) {
              int size = q.size();
              for (int i = 0; i < size; i++) {
                  TreeNode n = q.poll();
                  if (i == size - 1) res.add(n.val);
                  if (n.left != null) q.add(n.left);
                  if (n.right != null) q.add(n.right);
              }
          }
          return res;
      }''', source=S, optimal=True),
    A('DFS right-first', 'Visit right before left; when depth == res.size(), this is the first (rightmost) node at that depth.', 'O(n)', 'O(h)', '''
      dfs(node, d):
        if null: return
        if d == len(res): res.add(node.val)
        dfs(node.right, d+1); dfs(node.left, d+1)''', '''
      public List<Integer> rightSideView(TreeNode root) {
          List<Integer> res = new ArrayList<>();
          dfs(root, 0, res);
          return res;
      }

      private void dfs(TreeNode n, int d, List<Integer> res) {
          if (n == null) return;
          if (d == res.size()) res.add(n.val);
          dfs(n.right, d + 1, res);
          dfs(n.left, d + 1, res);
      }''', source=S),
  ],
  [])

P('count-good-nodes-in-binary-tree', ['tree', 'dfs'],
  """A node is good if no node on the path from the root to it has a greater value. Return the number of good nodes.""",
  [('root = [3,1,4,3,null,1,5]', '4', 'Nodes 3 (root), 4, 5 and the lower 3.'), ('root = [3,3,null,4,2]', '3')],
  ['1 ≤ nodes ≤ 10⁵'],
  ['Tree DFS with path state'], 'Carry the maximum value seen so far down the path; a node is good when its value ≥ that maximum.',
  [
    A('BFS carrying the path max', 'Queue of (node, max so far on its path). Same check, level by level.', 'O(n)', 'O(w)', '''
      queue = [(root, root.val)]; good = 0
      while queue:
        (n, mx) = pop()
        if n.val >= mx: good++
        push children with max(mx, n.val)
      return good''', '''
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
      }''', source=S),
    A('DFS with running max', 'dfs(node, maxSoFar): count 1 if node.val ≥ maxSoFar, then recurse with max(maxSoFar, node.val).', 'O(n)', 'O(h)', '''
      dfs(node, mx):
        if null: return 0
        good = node.val >= mx ? 1 : 0
        mx = max(mx, node.val)
        return good + dfs(left, mx) + dfs(right, mx)
      return dfs(root, root.val)''', '''
      public int goodNodes(TreeNode root) {
          return dfs(root, root.val);
      }

      private int dfs(TreeNode n, int mx) {
          if (n == null) return 0;
          int good = n.val >= mx ? 1 : 0;
          mx = Math.max(mx, n.val);
          return good + dfs(n.left, mx) + dfs(n.right, mx);
      }''', source=S, optimal=True),
  ],
  [])

P('validate-binary-search-tree', ['tree', 'bst', 'dfs'],
  """Return true if a binary tree is a valid BST: every node's left subtree has only smaller values, its right subtree only larger values, and both subtrees are BSTs.""",
  [('root = [2,1,3]', 'true'), ('root = [5,1,4,null,null,3,6]', 'false', '4 is in 5\'s right subtree but smaller than 5.')],
  ['1 ≤ nodes ≤ 10⁴', '-2³¹ ≤ val ≤ 2³¹ − 1'],
  ['DFS with bounds'], 'Each node must lie in an open range (low, high) inherited from its ancestors, not just compare with its parent.',
  [
    A('In-order traversal', 'An in-order traversal of a BST is strictly increasing; check each value against the previous one.', 'O(n)', 'O(h)', '''
      prev = null
      inorder(node):
        if null: return true
        if not inorder(left): return false
        if prev != null and node.val <= prev: return false
        prev = node.val
        return inorder(right)''', '''
      private Integer prev = null;

      public boolean isValidBST(TreeNode root) {
          if (root == null) return true;
          if (!isValidBST(root.left)) return false;
          if (prev != null && root.val <= prev) return false;
          prev = root.val;
          return isValidBST(root.right);
      }''', source=S),
    A('DFS with min/max bounds', 'valid(node, low, high): node.val must be strictly between; left child gets (low, node.val), right child gets (node.val, high).', 'O(n)', 'O(h)', '''
      valid(node, low, high):
        if null: return true
        if not (low < node.val < high): return false
        return valid(left, low, node.val) and valid(right, node.val, high)
      valid(root, -inf, +inf)''', '''
      public boolean isValidBST(TreeNode root) {
          return valid(root, Long.MIN_VALUE, Long.MAX_VALUE);
      }

      private boolean valid(TreeNode n, long low, long high) {
          if (n == null) return true;
          if (n.val <= low || n.val >= high) return false;
          return valid(n.left, low, n.val) && valid(n.right, n.val, high);
      }''', source=S, optimal=True),
  ],
  [])

P('kth-smallest-element-in-a-bst', ['tree', 'bst', 'dfs'],
  """Given the root of a BST and an integer k, return the k-th smallest value (1-indexed).""",
  [('root = [3,1,4,null,2], k = 1', '1'), ('root = [5,3,6,2,4,null,null,1], k = 3', '3')],
  ['1 ≤ k ≤ n ≤ 10⁴'],
  ['In-order traversal'], 'In-order traversal of a BST visits values in sorted order; stop at the k-th visit.',
  [
    A('Collect all, then index', 'In-order traverse into a list and return list[k−1].', 'O(n)', 'O(n)', '''
      list = inorder(root)
      return list[k-1]''', '''
      public int kthSmallest(TreeNode root, int k) {
          List<Integer> vals = new ArrayList<>();
          inorder(root, vals);
          return vals.get(k - 1);
      }

      private void inorder(TreeNode n, List<Integer> vals) {
          if (n == null) return;
          inorder(n.left, vals);
          vals.add(n.val);
          inorder(n.right, vals);
      }''', source=S),
    A('Recursive in-order with a counter', 'Keep a counter outside the recursion. Go all the way left, count the node, and if the counter equals k, that node is the answer; otherwise go right. Once found, every call just passes the answer up.', 'O(h + k)', 'O(h)', '''
      count = 0   (shared by all calls)
      kth(node, k):
        if node is null: return -1
        left = kth(node.left, k)
        if count == k: return left  // found
        count++
        if count == k: return node.val
        return kth(node.right, k)''', '''
      private int count = 0;

      public int kthSmallest(TreeNode root, int k) {
          if (root == null) return -1;
          int left = kthSmallest(root.left, k);
          if (count == k) return left; // already found on the left: pass it up
          count++;
          if (count == k) return root.val;
          return kthSmallest(root.right, k);
      }''', source=S, optimal=True),
    A('Iterative in-order, stop early', 'Use a stack: go left as far as possible, pop, count; when the count hits k, return. Then move to the right child.', 'O(h + k)', 'O(h)', '''
      stack = []; cur = root
      while true:
        while cur: push(cur); cur = cur.left
        cur = pop(); k--
        if k == 0: return cur.val
        cur = cur.right''', '''
      public int kthSmallest(TreeNode root, int k) {
          Deque<TreeNode> st = new ArrayDeque<>();
          TreeNode cur = root;
          while (true) {
              while (cur != null) {
                  st.push(cur);
                  cur = cur.left;
              }
              cur = st.pop();
              if (--k == 0) return cur.val;
              cur = cur.right;
          }
      }''', source=S),
    A('Morris traversal', 'In-order traversal with no stack: temporarily thread each node\'s in-order predecessor back to it, and remove the thread when you return.', 'O(n)', 'O(1)', '''
      cur = root
      while cur:
        if cur.left is null: visit(cur); cur = cur.right
        else:
          pre = rightmost node of cur.left (stop if pre.right == cur)
          if pre.right is null: pre.right = cur; cur = cur.left
          else: pre.right = null; visit(cur); cur = cur.right
      visit counts down k and returns the k-th value''', '''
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
      }''', source=S),
  ],
  ['Recursive: check the counter right after the left call returns. Without that check the recursion keeps counting and loses the answer.',
   'Make the counter an instance field, not static: LeetCode reuses the class, so a static one can keep its value between tests.',
   'Follow-up: with frequent inserts/deletes, store subtree sizes in each node to answer in O(h).'])

P('construct-binary-tree-from-preorder-and-inorder-traversal', ['tree', 'dfs', 'hashing', 'divide-and-conquer'],
  """Given the preorder and inorder traversals of a binary tree with unique values, rebuild and return the tree.""",
  [('preorder = [3,9,20,15,7], inorder = [9,3,15,20,7]', '[3,9,20,null,null,15,7]'), ('preorder = [-1], inorder = [-1]', '[-1]')],
  ['1 ≤ n ≤ 3000', 'Values are unique'],
  ['Divide and conquer', 'Hashing'], 'preorder[0] is the root. Its position in inorder splits the inorder into left and right subtrees, which also tells you how many preorder entries belong to the left subtree.',
  [
    A('Slice arrays recursively', 'Root = preorder[0]; find mid in inorder by scanning; recurse on copied slices.', 'O(n²)', 'O(n²)', '''
      build(pre, in):
        if empty: return null
        root = pre[0]; mid = index of root in in
        root.left = build(pre[1..mid], in[0..mid-1])
        root.right = build(pre[mid+1..], in[mid+1..])''', '''
      public TreeNode buildTree(int[] preorder, int[] inorder) {
          if (preorder.length == 0) return null;
          TreeNode root = new TreeNode(preorder[0]);
          int mid = 0;
          while (inorder[mid] != preorder[0]) mid++;
          root.left = buildTree(Arrays.copyOfRange(preorder, 1, mid + 1), Arrays.copyOfRange(inorder, 0, mid));
          root.right = buildTree(Arrays.copyOfRange(preorder, mid + 1, preorder.length), Arrays.copyOfRange(inorder, mid + 1, inorder.length));
          return root;
      }''', source=S),
    A('Index map + preorder pointer', 'Map value → inorder index. Keep a global preorder index; build(left, right) over an inorder range takes the next preorder value as root and recurses left then right.', 'O(n)', 'O(n)', '''
      pos = map value -> inorder index; p = 0
      build(lo, hi):
        if lo > hi: return null
        root = new Node(preorder[p++])
        m = pos[root.val]
        root.left = build(lo, m - 1)
        root.right = build(m + 1, hi)
        return root
      build(0, n - 1)''', '''
      private int p = 0;
      private final Map<Integer, Integer> pos = new HashMap<>();

      public TreeNode buildTree(int[] preorder, int[] inorder) {
          for (int i = 0; i < inorder.length; i++) pos.put(inorder[i], i);
          return build(preorder, 0, inorder.length - 1);
      }

      private TreeNode build(int[] preorder, int lo, int hi) {
          if (lo > hi) return null;
          TreeNode root = new TreeNode(preorder[p++]);
          int m = pos.get(root.val);
          root.left = build(preorder, lo, m - 1);
          root.right = build(preorder, m + 1, hi);
          return root;
      }''', source=S, optimal=True),
  ],
  ['Build the LEFT subtree before the right: the preorder pointer must consume left-subtree values first.'])

P('binary-tree-maximum-path-sum', ['tree', 'dfs'],
  """A path is any sequence of connected nodes, each used at most once, not necessarily through the root. Return the maximum sum of node values over all non-empty paths.""",
  [('root = [1,2,3]', '6', '2 → 1 → 3'), ('root = [-10,9,20,null,null,15,7]', '42', '15 → 20 → 7')],
  ['1 ≤ nodes ≤ 3·10⁴', '-1000 ≤ val ≤ 1000'],
  ['Tree DFS (gain + global answer)'], 'At each node, the best path that bends there is val + max(0, leftGain) + max(0, rightGain). What you return upward can use only one side: val + max(0, leftGain, rightGain).',
  [
    A('DFS returning one-sided gain', 'dfs returns the best downward path starting at the node (drop negative branches). Update a global best with the two-sided path at every node.', 'O(n)', 'O(h)', '''
      best = -inf
      gain(node):
        if null: return 0
        l = max(0, gain(left)); r = max(0, gain(right))
        best = max(best, node.val + l + r)
        return node.val + max(l, r)''', '''
      private int best = Integer.MIN_VALUE;

      public int maxPathSum(TreeNode root) {
          gain(root);
          return best;
      }

      private int gain(TreeNode n) {
          if (n == null) return 0;
          int l = Math.max(0, gain(n.left));
          int r = Math.max(0, gain(n.right));
          best = Math.max(best, n.val + l + r);
          return n.val + Math.max(l, r);
      }''', source=S, optimal=True),
  ],
  [])

P('serialize-and-deserialize-binary-tree', ['tree', 'dfs', 'bfs', 'design'],
  """Design serialize, which turns a binary tree into a string, and deserialize, which rebuilds the same tree from that string.""",
  [('root = [1,2,3,null,null,4,5]', 'deserialize(serialize(root)) gives the same tree')],
  ['0 ≤ nodes ≤ 10⁴', '-1000 ≤ val ≤ 1000'],
  ['Pre-order DFS with null markers'], 'Pre-order with an explicit marker for null (e.g. "N") describes the tree uniquely, so deserialization can read tokens in the same order.',
  [
    A('BFS level order', 'Serialize level by level with "N" for missing children; deserialize by attaching two children to each node popped from a queue.', 'O(n)', 'O(n)', '''
      serialize: BFS, write val or N for each slot
      deserialize: queue of nodes; for each, read next two tokens as children''', '''
      public String serialize(TreeNode root) {
          if (root == null) return "";
          StringBuilder sb = new StringBuilder();
          Deque<TreeNode> q = new LinkedList<>();
          q.add(root);
          while (!q.isEmpty()) {
              TreeNode n = q.poll();
              if (n == null) { sb.append("N,"); continue; }
              sb.append(n.val).append(',');
              q.add(n.left);
              q.add(n.right);
          }
          return sb.toString();
      }

      public TreeNode deserialize(String data) {
          if (data.isEmpty()) return null;
          String[] t = data.split(",");
          TreeNode root = new TreeNode(Integer.parseInt(t[0]));
          Deque<TreeNode> q = new ArrayDeque<>(List.of(root));
          int i = 1;
          while (!q.isEmpty()) {
              TreeNode n = q.poll();
              if (!t[i].equals("N")) { n.left = new TreeNode(Integer.parseInt(t[i])); q.add(n.left); }
              i++;
              if (!t[i].equals("N")) { n.right = new TreeNode(Integer.parseInt(t[i])); q.add(n.right); }
              i++;
          }
          return root;
      }''', source=S),
    A('Pre-order DFS', 'serialize: val, then left, then right, writing "N" for null. deserialize: read tokens with a shared index and rebuild recursively in the same order.', 'O(n)', 'O(n)', '''
      ser(node): if null: write "N" else: write val; ser(left); ser(right)
      des(): tok = next token
             if tok == "N": return null
             node = new Node(tok); node.left = des(); node.right = des()
             return node''', '''
      public String serialize(TreeNode root) {
          StringBuilder sb = new StringBuilder();
          ser(root, sb);
          return sb.toString();
      }

      private void ser(TreeNode n, StringBuilder sb) {
          if (n == null) { sb.append("N,"); return; }
          sb.append(n.val).append(',');
          ser(n.left, sb);
          ser(n.right, sb);
      }

      private int i;

      public TreeNode deserialize(String data) {
          i = 0;
          return des(data.split(","));
      }

      private TreeNode des(String[] t) {
          if (t[i].equals("N")) { i++; return null; }
          TreeNode n = new TreeNode(Integer.parseInt(t[i++]));
          n.left = des(t);
          n.right = des(t);
          return n;
      }''', source=S, optimal=True),
  ],
  [])
