from lib import A, P

P('reverse-linked-list', ['linked-list'],
  """Given the head of a singly linked list, reverse the list and return the new head.""",
  [('head = [1,2,3,4,5]', '[5,4,3,2,1]'), ('head = []', '[]')],
  ['0 ≤ number of nodes ≤ 5000'],
  ['Linked list', 'Three pointers'], 'Walk the list once, flipping each next pointer to point backwards. Save the next node before you overwrite the pointer.',
  [
    A('Recursion', 'Reverse the rest of the list, then make head.next point back to head.', 'O(n)', 'O(n) stack', '''
      reverse(head):
        if head is null or head.next is null: return head
        newHead = reverse(head.next)
        head.next.next = head
        head.next = null
        return newHead''', '''
      public ListNode reverseList(ListNode head) {
          if (head == null || head.next == null) return head;
          ListNode newHead = reverseList(head.next);
          head.next.next = head;
          head.next = null;
          return newHead;
      }''', source='added'),
    A('Iterative, three pointers', 'prev = null, curr = head. Each step: ahead = curr.next; curr.next = prev; prev = curr; curr = ahead. Return prev.', 'O(n)', 'O(1)', '''
      prev = null, curr = head
      while curr != null:
        ahead = curr.next
        curr.next = prev
        prev = curr
        curr = ahead
      return prev''', '''
      public ListNode reverseList(ListNode head) {
          ListNode prev = null, curr = head;
          while (curr != null) {
              ListNode ahead = curr.next;
              curr.next = prev;
              prev = curr;
              curr = ahead;
          }
          return prev;
      }''', optimal=True),
  ],
  ['Return prev, not curr: curr is null when the loop ends.', 'In the recursive version, set head.next = null or the old head keeps a cycle.'])

P('merge-two-sorted-lists', ['linked-list'],
  """Given the heads of two sorted linked lists, splice their nodes into one sorted list and return its head.""",
  [('list1 = [1,2,4], list2 = [1,3,4]', '[1,1,2,3,4,4]'), ('list1 = [], list2 = [0]', '[0]')],
  ['0 ≤ nodes in each list ≤ 50', 'Both lists sorted non-decreasing'],
  ['Linked list', 'Dummy node'], 'A dummy head and a tail pointer: repeatedly attach the smaller front node, then attach whatever is left over.',
  [
    A('Recursion', 'The smaller head comes first; its next is the merge of the rest.', 'O(n + m)', 'O(n + m) stack', '''
      merge(a, b):
        if a null: return b; if b null: return a
        if a.val <= b.val: a.next = merge(a.next, b); return a
        b.next = merge(a, b.next); return b''', '''
      public ListNode mergeTwoLists(ListNode a, ListNode b) {
          if (a == null) return b;
          if (b == null) return a;
          if (a.val <= b.val) {
              a.next = mergeTwoLists(a.next, b);
              return a;
          }
          b.next = mergeTwoLists(a, b.next);
          return b;
      }''', source='added'),
    A('Dummy node + tail', 'dummy = tail. While both lists have nodes, point tail.next at the smaller and advance that list and tail. Attach the leftover list.', 'O(n + m)', 'O(1)', '''
      dummy = new node; tail = dummy
      while l1 and l2:
        if l1.val <= l2.val: tail.next = l1; l1 = l1.next
        else: tail.next = l2; l2 = l2.next
        tail = tail.next
      tail.next = l1 ?? l2
      return dummy.next''', '''
      public ListNode mergeTwoLists(ListNode list1, ListNode list2) {
          ListNode dummy = new ListNode(-1), tail = dummy;
          while (list1 != null && list2 != null) {
              if (list1.val <= list2.val) {
                  tail.next = list1;
                  list1 = list1.next;
              } else {
                  tail.next = list2;
                  list2 = list2.next;
              }
              tail = tail.next;
          }
          tail.next = list1 != null ? list1 : list2;
          return dummy.next;
      }''', optimal=True),
  ],
  ['Return dummy.next, not dummy.', 'Leftovers are already sorted, so attach them in one step instead of looping.'])

P('reorder-list', ['linked-list', 'fast-slow-pointers'],
  """Given a list L0 → L1 → … → Ln, reorder it in place to L0 → Ln → L1 → Ln−1 → L2 → … by changing links (not values).""",
  [('head = [1,2,3,4]', '[1,4,2,3]'), ('head = [1,2,3,4,5]', '[1,5,2,4,3]')],
  ['1 ≤ nodes ≤ 5·10⁴'],
  ['Fast & slow pointers', 'Reverse', 'Merge'], 'Three classic steps: find the middle with fast/slow pointers, cut and reverse the second half, then weave the two halves together.',
  [
    A('Index map', 'Store every node in a map (or array) by index; then link left and right ends alternately moving inward, and end with next = null.', 'O(n)', 'O(n)', '''
      nodes = list of all nodes
      l = 0, r = n - 1
      while l < r:
        nodes[r].next = nodes[l].next
        nodes[l].next = nodes[r]
        l++, r--
      nodes[l].next = null''', '''
      public void reorderList(ListNode head) {
          List<ListNode> nodes = new ArrayList<>();
          for (ListNode p = head; p != null; p = p.next) nodes.add(p);
          int l = 0, r = nodes.size() - 1;
          while (l < r) {
              nodes.get(r).next = nodes.get(l).next;
              nodes.get(l).next = nodes.get(r);
              l++;
              r--;
          }
          nodes.get(l).next = null;
      }'''),
    A('Middle, reverse, merge', '1) slow/fast to find the middle. 2) Reverse slow.next onward and cut slow.next = null. 3) Alternate nodes from the first half and the reversed second half.', 'O(n)', 'O(1)', '''
      slow = fast = head
      while fast and fast.next: slow = slow.next; fast = fast.next.next
      second = reverse(slow.next); slow.next = null
      first = head
      while second:
        f = first.next; s = second.next
        first.next = second; second.next = f
        first = f; second = s''', '''
      public void reorderList(ListNode head) {
          if (head == null || head.next == null) return;
          ListNode slow = head, fast = head;
          while (fast != null && fast.next != null) {
              slow = slow.next;
              fast = fast.next.next;
          }
          ListNode prev = null, curr = slow.next;
          slow.next = null;
          while (curr != null) {
              ListNode ahead = curr.next;
              curr.next = prev;
              prev = curr;
              curr = ahead;
          }
          ListNode first = head, second = prev;
          while (second != null) {
              ListNode f = first.next, s = second.next;
              first.next = second;
              second.next = f;
              first = f;
              second = s;
          }
      }''', optimal=True),
  ],
  ['Cut the list at the middle (slow.next = null) or you create a cycle.', 'The second half is never longer than the first, so loop while second != null.'])

P('remove-nth-node-from-end-of-list', ['linked-list', 'two-pointers'],
  """Given the head of a linked list, remove the n-th node from the end and return the head.""",
  [('head = [1,2,3,4,5], n = 2', '[1,2,3,5]'), ('head = [1], n = 1', '[]')],
  ['1 ≤ size ≤ 30', '1 ≤ n ≤ size'],
  ['Two pointers (gap)'], 'Give the first pointer a head start of n+1 steps from a dummy node. When it falls off the end, the second pointer sits just before the node to delete.',
  [
    A('Two passes', 'Count the length L, then walk to node L − n − 1 (from a dummy) and unlink the next node.', 'O(L)', 'O(1)', '''
      L = length(head)
      dummy.next = head; p = dummy
      repeat L - n times: p = p.next
      p.next = p.next.next
      return dummy.next''', '''
      public ListNode removeNthFromEnd(ListNode head, int n) {
          int len = 0;
          for (ListNode p = head; p != null; p = p.next) len++;
          ListNode dummy = new ListNode(0, head), p = dummy;
          for (int i = 0; i < len - n; i++) p = p.next;
          p.next = p.next.next;
          return dummy.next;
      }''', source='added'),
    A('One pass with a gap', 'dummy(−1, head); first = second = dummy. Move first n+1 times. Then move both until first is null. second.next is the target: skip it.', 'O(L)', 'O(1)', '''
      dummy.next = head; first = second = dummy
      repeat n + 1 times: first = first.next
      while first != null: first = first.next; second = second.next
      second.next = second.next.next
      return dummy.next''', '''
      public ListNode removeNthFromEnd(ListNode head, int n) {
          ListNode dummy = new ListNode(-1, head), first = dummy, second = dummy;
          for (int i = 0; i <= n; i++) first = first.next;
          while (first != null) {
              first = first.next;
              second = second.next;
          }
          second.next = second.next.next;
          return dummy.next;
      }''', optimal=True),
  ],
  ['The dummy node handles removing the head itself (n == size).', 'The gap is n + 1 so that second stops one node BEFORE the one to delete.'])

P('copy-list-with-random-pointer', ['linked-list', 'hashing'],
  """Each node of a linked list has next and a random pointer (to any node or null). Return a deep copy: brand-new nodes whose next and random pointers mirror the original structure.""",
  [('head = [[7,null],[13,0],[11,4],[10,2],[1,0]]', 'An identical-looking list of new nodes', 'Pairs are [val, index of random].')],
  ['0 ≤ n ≤ 1000', 'random is null or points to a node in the list'],
  ['Hashing', 'Interweaving nodes'], 'You need a way to find "the copy of node X". A map gives it directly; interleaving copies right after originals gives it for free: copy(X) = X.next.',
  [
    A('Brute force by counting steps', 'Copy the next chain first. For each original node, find how many steps from head its random target is, then walk that many steps in the copy.', 'O(n²)', 'O(1)', '''
      copy the list using next only
      for each original node o (and its copy c):
        k = steps from head to o.random (or none)
        c.random = node k steps from copyHead''', '''
      public Node copyRandomList(Node head) {
          Node dummy = new Node(0), t = dummy;
          for (Node p = head; p != null; p = p.next) {
              t.next = new Node(p.val);
              t = t.next;
          }
          Node o = head, c = dummy.next;
          while (o != null) {
              if (o.random != null) {
                  int k = 0;
                  for (Node p = head; p != o.random; p = p.next) k++;
                  Node target = dummy.next;
                  while (k-- > 0) target = target.next;
                  c.random = target;
              }
              o = o.next;
              c = c.next;
          }
          return dummy.next;
      }'''),
    A('HashMap original → copy', 'Pass 1: create a copy of each node and map original → copy (no links). Pass 2: copy.next = map[orig.next], copy.random = map[orig.random].', 'O(n)', 'O(n)', '''
      map = {}
      for o in list: map[o] = new Node(o.val)
      for o in list:
        map[o].next = map[o.next]
        map[o].random = map[o.random]
      return map[head]''', '''
      public Node copyRandomList(Node head) {
          Map<Node, Node> map = new HashMap<>();
          for (Node p = head; p != null; p = p.next) map.put(p, new Node(p.val));
          for (Node p = head; p != null; p = p.next) {
              map.get(p).next = map.get(p.next);
              map.get(p).random = map.get(p.random);
          }
          return map.get(head);
      }'''),
    A('Interweave copies', '1) Insert each copy right after its original: A→A\'→B→B\'. 2) copy.random = orig.random.next. 3) Split the two lists apart.', 'O(n)', 'O(1) extra', '''
      for o in list: insert new Node(o.val) after o
      for o in originals: if o.random: o.next.random = o.random.next
      split: restore original next pointers, chain the copies
      return head of copies''', '''
      public Node copyRandomList(Node head) {
          if (head == null) return null;
          for (Node p = head; p != null; p = p.next.next) {
              Node copy = new Node(p.val);
              copy.next = p.next;
              p.next = copy;
          }
          for (Node p = head; p != null; p = p.next.next)
              if (p.random != null) p.next.random = p.random.next;
          Node res = head.next;
          for (Node p = head; p != null; p = p.next) {
              Node copy = p.next;
              p.next = copy.next;
              if (copy.next != null) copy.next = copy.next.next;
          }
          return res;
      }''', optimal=True),
  ],
  ['map.get(null) returns null, which handles null next/random for free.', 'In the interweave split, restore the original list too; the grader checks it was not modified.'])

P('add-two-numbers', ['linked-list', 'math'],
  """Two non-empty linked lists store non-negative integers with digits in reverse order (ones digit first). Return their sum as a linked list in the same format.""",
  [('l1 = [2,4,3], l2 = [5,6,4]', '[7,0,8]', '342 + 465 = 807'), ('l1 = [9,9,9,9], l2 = [9,9]', '[8,9,0,0,1]')],
  ['1 ≤ nodes ≤ 100 each', 'No leading zeros except the number 0'],
  ['Linked list', 'Carry'], 'Grade-school addition: add digit by digit from the ones place with a carry. Keep going while either list has digits OR carry is non-zero.',
  [
    A('Convert with BigInteger', 'Read each list into a reversed digit string, add as BigIntegers, write the sum back reversed.', 'O(n + m)', 'O(n + m)', '''
      a = BigInteger(reverse(digits of l1))
      b = BigInteger(reverse(digits of l2))
      s = reverse(string(a + b))
      build list from s''', '''
      public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
          BigInteger a = new BigInteger(digits(l1)), b = new BigInteger(digits(l2));
          String sum = new StringBuilder(a.add(b).toString()).reverse().toString();
          ListNode dummy = new ListNode(0), cur = dummy;
          for (char c : sum.toCharArray()) {
              cur.next = new ListNode(c - '0');
              cur = cur.next;
          }
          return dummy.next;
      }

      private String digits(ListNode head) {
          StringBuilder sb = new StringBuilder();
          for (ListNode p = head; p != null; p = p.next) sb.append(p.val);
          return sb.reverse().toString();
      }'''),
    A('Digit by digit with carry', 'Walk both lists together. sum = a + b + carry; new node sum % 10; carry = sum / 10. Continue while either list or the carry remains.', 'O(max(n, m))', 'O(1) extra', '''
      dummy; cur = dummy; carry = 0
      while l1 or l2 or carry:
        sum = (l1?.val or 0) + (l2?.val or 0) + carry
        carry = sum / 10
        cur.next = new Node(sum % 10); cur = cur.next
        advance l1, l2
      return dummy.next''', '''
      public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
          ListNode dummy = new ListNode(-1), cur = dummy;
          int carry = 0;
          while (l1 != null || l2 != null || carry != 0) {
              int sum = carry;
              if (l1 != null) { sum += l1.val; l1 = l1.next; }
              if (l2 != null) { sum += l2.val; l2 = l2.next; }
              carry = sum / 10;
              cur.next = new ListNode(sum % 10);
              cur = cur.next;
          }
          return dummy.next;
      }''', optimal=True),
  ],
  ['Do not forget the final carry: 5 + 5 = [0,1].', 'Lists up to 100 digits overflow long, which is why the conversion approach needs BigInteger.'])

P('linked-list-cycle', ['linked-list', 'fast-slow-pointers'],
  """Given the head of a linked list, return true if some node can be reached again by following next pointers (the list has a cycle).""",
  [('head = [3,2,0,-4], tail connects to index 1', 'true'), ('head = [1], no cycle', 'false')],
  ['0 ≤ nodes ≤ 10⁴', 'Follow-up: O(1) memory'],
  ["Floyd's cycle detection"], 'Move slow by one and fast by two. If there is a cycle, fast laps slow and they meet; if not, fast reaches null.',
  [
    A('HashSet of visited nodes', 'Walk the list; if a node is already in the set, there is a cycle.', 'O(n)', 'O(n)', '''
      seen = set
      for p in list:
        if p in seen: return true
        seen.add(p)
      return false''', '''
      public boolean hasCycle(ListNode head) {
          Set<ListNode> seen = new HashSet<>();
          for (ListNode p = head; p != null; p = p.next)
              if (!seen.add(p)) return true;
          return false;
      }''', source='added'),
    A('Fast and slow pointers', 'slow = slow.next, fast = fast.next.next. If they ever point to the same node, there is a cycle.', 'O(n)', 'O(1)', '''
      slow = fast = head
      while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow == fast: return true
      return false''', '''
      public boolean hasCycle(ListNode head) {
          ListNode slow = head, fast = head;
          while (fast != null && fast.next != null) {
              slow = slow.next;
              fast = fast.next.next;
              if (slow == fast) return true;
          }
          return false;
      }''', optimal=True),
  ],
  ['Check fast and fast.next before jumping two steps.', 'Follow-up (LC 142): to find where the cycle starts, reset one pointer to head after they meet and move both by one; they meet at the start.'])

P('find-the-duplicate-number', ['fast-slow-pointers', 'binary-search', 'linked-list'],
  """nums has n + 1 integers, each in the range [1, n], so at least one value repeats; exactly one value is repeated (possibly many times). Find it without modifying the array and using O(1) extra space.""",
  [('nums = [1,3,4,2,2]', '2'), ('nums = [3,1,3,4,2]', '3')],
  ['1 ≤ n ≤ 10⁵', 'nums.length == n + 1', '1 ≤ nums[i] ≤ n'],
  ["Floyd's cycle detection"], 'Treat i → nums[i] as a linked list. Two indices point to the duplicate value, so the "list" has a cycle whose entrance is the duplicate.',
  [
    A('Brute force', 'Compare every pair.', 'O(n²)', 'O(1)', '''
      for i < j: if nums[i] == nums[j]: return nums[i]''', '''
      public int findDuplicate(int[] nums) {
          for (int i = 0; i < nums.length; i++)
              for (int j = i + 1; j < nums.length; j++)
                  if (nums[i] == nums[j]) return nums[i];
          return -1;
      }'''),
    A('Sorting', 'Sort, then the duplicate sits next to itself. Modifies the array.', 'O(n log n)', 'O(log n) sort stack', '''
      sort(nums)
      for i in 1..n: if nums[i] == nums[i-1]: return nums[i]''', '''
      public int findDuplicate(int[] nums) {
          Arrays.sort(nums);
          for (int i = 1; i < nums.length; i++) if (nums[i] == nums[i - 1]) return nums[i];
          return -1;
      }''', source='added'),
    A('HashSet', 'Return the first value already in the set.', 'O(n)', 'O(n)', '''
      seen = set
      for x in nums: if x in seen: return x; seen.add(x)''', '''
      public int findDuplicate(int[] nums) {
          Set<Integer> seen = new HashSet<>();
          for (int x : nums) if (!seen.add(x)) return x;
          return -1;
      }'''),
    A('Binary search on the value range', 'Pigeonhole: if more than mid numbers are ≤ mid, the duplicate is in [1, mid]. Binary-search the value, counting each time. Does not modify the array.', 'O(n log n)', 'O(1)', '''
      lo = 1, hi = n
      while lo < hi:
        mid = (lo + hi) / 2
        cnt = count of x in nums with x <= mid
        if cnt > mid: hi = mid else: lo = mid + 1
      return lo''', '''
      public int findDuplicate(int[] nums) {
          int lo = 1, hi = nums.length - 1;
          while (lo < hi) {
              int mid = (lo + hi) / 2, cnt = 0;
              for (int x : nums) if (x <= mid) cnt++;
              if (cnt > mid) hi = mid;
              else lo = mid + 1;
          }
          return lo;
      }''', source='added'),
    A('Mark visited by negating', 'Values are in [1, n], so use index |x| − 1 as a flag: negate it the first time; if it is already negative, |x| is the duplicate. Modifies the array.', 'O(n)', 'O(1)', '''
      for x in nums:
        idx = |x| - 1
        if nums[idx] < 0: return |x|
        nums[idx] = -nums[idx]''', '''
      public int findDuplicate(int[] nums) {
          for (int i = 0; i < nums.length; i++) {
              int idx = Math.abs(nums[i]) - 1;
              if (nums[idx] < 0) return idx + 1;
              nums[idx] = -nums[idx];
          }
          return -1;
      }'''),
    A("Floyd's cycle detection", 'slow = nums[slow], fast = nums[nums[fast]] until they meet. Reset slow to nums[0] (start) and move both one step at a time; where they meet is the duplicate.', 'O(n)', 'O(1)', '''
      slow = fast = nums[0]
      do: slow = nums[slow]; fast = nums[nums[fast]] while slow != fast
      slow = nums[0]
      while slow != fast: slow = nums[slow]; fast = nums[fast]
      return slow''', '''
      public int findDuplicate(int[] nums) {
          int slow = nums[0], fast = nums[0];
          do {
              slow = nums[slow];
              fast = nums[nums[fast]];
          } while (slow != fast);
          slow = nums[0];
          while (slow != fast) {
              slow = nums[slow];
              fast = nums[fast];
          }
          return slow;
      }''', optimal=True),
  ],
  ['The negation trick breaks the "don\'t modify the array" rule; mention it as a trade-off.', 'Use do-while for phase 1: both pointers start equal.'])

P('lru-cache', ['design', 'hashing', 'linked-list'],
  """Design an LRU (least recently used) cache with a fixed capacity: get(key) returns the value or -1, put(key, value) inserts or updates, and when the cache is full the least recently used key is evicted. Both must run in O(1) on average.""",
  [('LRUCache(2); put(1,1); put(2,2); get(1); put(3,3); get(2); put(4,4); get(1); get(3); get(4)', '1, -1, -1, 3, 4', 'put(3) evicts 2; put(4) evicts 1.')],
  ['1 ≤ capacity ≤ 3000', 'At most 2·10⁵ calls'],
  ['Hash map + doubly linked list'], 'The map finds a node in O(1); the doubly linked list keeps usage order and removes/inserts any node in O(1). Most recent sits next to head, the LRU sits next to tail.',
  [
    A('LinkedHashMap', 'Java\'s LinkedHashMap with access order and removeEldestEntry is a built-in LRU.', 'O(1)', 'O(capacity)', '''
      map = LinkedHashMap(accessOrder = true)
      removeEldestEntry: size > capacity''', '''
      class LRUCache extends LinkedHashMap<Integer, Integer> {
          private final int cap;

          public LRUCache(int capacity) {
              super(capacity, 0.75f, true);
              this.cap = capacity;
          }
          public int get(int key) { return super.getOrDefault(key, -1); }
          public void put(int key, int value) { super.put(key, value); }

          @Override
          protected boolean removeEldestEntry(Map.Entry<Integer, Integer> eldest) {
              return size() > cap;
          }
      }''', source='added'),
    A('HashMap + doubly linked list', 'Dummy head ⇄ tail. get: if present, move the node next to head and return it. put: if present, update and move to head; else if full, remove tail.prev from list and map; insert the new node next to head.', 'O(1)', 'O(capacity)', '''
      map: key -> node;  head <-> ... <-> tail (dummies)
      get(key):
        if key not in map: return -1
        remove(node); addAfterHead(node); return node.val
      put(key, val):
        if key in map: node.val = val; remove(node)
        else:
          if size == cap: lru = tail.prev; remove(lru); map.delete(lru.key)
          node = new Node(key, val)
        addAfterHead(node); map[key] = node''', '''
      class LRUCache {
          private static class Node {
              int key, val;
              Node prev, next;
              Node(int k, int v) { key = k; val = v; }
          }

          private final Map<Integer, Node> map = new HashMap<>();
          private final Node head = new Node(0, 0), tail = new Node(0, 0);
          private final int cap;

          public LRUCache(int capacity) {
              cap = capacity;
              head.next = tail;
              tail.prev = head;
          }

          public int get(int key) {
              Node n = map.get(key);
              if (n == null) return -1;
              remove(n);
              addFirst(n);
              return n.val;
          }

          public void put(int key, int value) {
              Node n = map.get(key);
              if (n != null) {
                  n.val = value;
                  remove(n);
              } else {
                  if (map.size() == cap) {
                      Node lru = tail.prev;
                      remove(lru);
                      map.remove(lru.key);
                  }
                  n = new Node(key, value);
                  map.put(key, n);
              }
              addFirst(n);
          }

          private void addFirst(Node n) {
              n.next = head.next;
              n.prev = head;
              head.next.prev = n;
              head.next = n;
          }

          private void remove(Node n) {
              n.prev.next = n.next;
              n.next.prev = n.prev;
          }
      }''', optimal=True),
  ],
  ['Store the key inside the node, so eviction can delete it from the map.', 'Dummy head and tail remove every null check from add/remove.', 'A get counts as a "use": move the node to the front.'])

P('merge-k-sorted-lists', ['linked-list', 'heap', 'divide-and-conquer'],
  """Given an array of k sorted linked lists, merge them all into one sorted linked list and return it.""",
  [('lists = [[1,4,5],[1,3,4],[2,6]]', '[1,1,2,3,4,4,5,6]'), ('lists = []', '[]')],
  ['0 ≤ k ≤ 10⁴', 'Total nodes N ≤ 10⁴', 'Each list sorted ascending'],
  ['Min-heap', 'Divide and conquer'], 'Always take the smallest current head among k lists. A min-heap of the k heads does this in O(log k) per node; pairwise merging does the same total work.',
  [
    A('Collect and sort', 'Put every value in an array, sort it, and build a new list.', 'O(N log N)', 'O(N)', '''
      vals = all values from all lists
      sort(vals)
      build a list from vals''', '''
      public ListNode mergeKLists(ListNode[] lists) {
          List<Integer> vals = new ArrayList<>();
          for (ListNode l : lists) for (ListNode p = l; p != null; p = p.next) vals.add(p.val);
          Collections.sort(vals);
          ListNode dummy = new ListNode(0), t = dummy;
          for (int v : vals) { t.next = new ListNode(v); t = t.next; }
          return dummy.next;
      }''', source='added'),
    A('Merge one by one', 'Merge list 1 with list 2, the result with list 3, and so on.', 'O(N · k)', 'O(1)', '''
      res = null
      for list in lists: res = mergeTwo(res, list)
      return res''', '''
      public ListNode mergeKLists(ListNode[] lists) {
          ListNode res = null;
          for (ListNode l : lists) res = mergeTwo(res, l);
          return res;
      }

      private ListNode mergeTwo(ListNode a, ListNode b) {
          ListNode dummy = new ListNode(0), t = dummy;
          while (a != null && b != null) {
              if (a.val <= b.val) { t.next = a; a = a.next; }
              else { t.next = b; b = b.next; }
              t = t.next;
          }
          t.next = a != null ? a : b;
          return dummy.next;
      }''', source='added'),
    A('Min-heap of list heads', 'Push every non-null head into a min-heap. Pop the smallest, append it, push its next.', 'O(N log k)', 'O(k)', '''
      heap = min-heap of non-null heads
      dummy; tail = dummy
      while heap not empty:
        node = pop(); tail.next = node; tail = node
        if node.next: push(node.next)
      return dummy.next''', '''
      public ListNode mergeKLists(ListNode[] lists) {
          PriorityQueue<ListNode> heap = new PriorityQueue<>((a, b) -> a.val - b.val);
          for (ListNode l : lists) if (l != null) heap.add(l);
          ListNode dummy = new ListNode(0), tail = dummy;
          while (!heap.isEmpty()) {
              ListNode node = heap.poll();
              tail.next = node;
              tail = node;
              if (node.next != null) heap.add(node.next);
          }
          return dummy.next;
      }''', source='added', optimal=True),
    A('Divide and conquer', 'Merge lists in pairs (0+1, 2+3, …), halving the number of lists each round.', 'O(N log k)', 'O(1) (iterative)', '''
      interval = 1
      while interval < k:
        for i in 0, 2*interval, ...: lists[i] = mergeTwo(lists[i], lists[i+interval])
        interval *= 2
      return lists[0]''', '''
      public ListNode mergeKLists(ListNode[] lists) {
          if (lists.length == 0) return null;
          for (int step = 1; step < lists.length; step *= 2)
              for (int i = 0; i + step < lists.length; i += 2 * step)
                  lists[i] = mergeTwo(lists[i], lists[i + step]);
          return lists[0];
      }

      private ListNode mergeTwo(ListNode a, ListNode b) {
          ListNode dummy = new ListNode(0), t = dummy;
          while (a != null && b != null) {
              if (a.val <= b.val) { t.next = a; a = a.next; }
              else { t.next = b; b = b.next; }
              t = t.next;
          }
          t.next = a != null ? a : b;
          return dummy.next;
      }''', source='added'),
  ],
  ['Skip null lists when filling the heap.', 'Comparator a.val − b.val is safe here (values within ±10⁴).'])

P('reverse-nodes-in-k-group', ['linked-list'],
  """Reverse the nodes of a linked list k at a time and return the new head. If fewer than k nodes remain at the end, leave them as they are. Only change links, not values.""",
  [('head = [1,2,3,4,5], k = 2', '[2,1,4,3,5]'), ('head = [1,2,3,4,5], k = 3', '[3,2,1,4,5]')],
  ['1 ≤ k ≤ n ≤ 5000', 'Follow-up: O(1) extra memory'],
  ['Linked list', 'Reverse in groups'], 'Before reversing, check that k nodes exist. Reverse exactly those k, then stitch: the node before the group points to the new group head, and the old group head (now its tail) points to what follows.',
  [
    A('Recursion', 'Check k nodes exist, reverse them, and set the old head\'s next to the recursive result for the rest.', 'O(n)', 'O(n / k) stack', '''
      reverseK(head):
        if fewer than k nodes from head: return head
        reverse the first k nodes -> newHead
        head.next = reverseK(node after the group)
        return newHead''', '''
      public ListNode reverseKGroup(ListNode head, int k) {
          ListNode p = head;
          for (int i = 0; i < k; i++) {
              if (p == null) return head;
              p = p.next;
          }
          ListNode prev = reverseKGroup(p, k), curr = head;
          for (int i = 0; i < k; i++) {
              ListNode next = curr.next;
              curr.next = prev;
              prev = curr;
              curr = next;
          }
          return prev;
      }''', source='added'),
    A('Iterative with a dummy', 'groupPrev starts at a dummy. Find the k-th node; if missing, stop. Reverse the group with prev = kth.next, then link groupPrev.next to kth and move groupPrev to the old group head.', 'O(n)', 'O(1)', '''
      dummy.next = head; groupPrev = dummy
      loop:
        kth = node k steps after groupPrev; if null: break
        groupNext = kth.next
        prev = groupNext, curr = groupPrev.next
        while curr != groupNext: reverse one link
        oldHead = groupPrev.next
        groupPrev.next = kth; groupPrev = oldHead
      return dummy.next''', '''
      public ListNode reverseKGroup(ListNode head, int k) {
          ListNode dummy = new ListNode(0, head), groupPrev = dummy;
          while (true) {
              ListNode kth = groupPrev;
              for (int i = 0; i < k && kth != null; i++) kth = kth.next;
              if (kth == null) break;
              ListNode groupNext = kth.next;
              ListNode prev = groupNext, curr = groupPrev.next;
              while (curr != groupNext) {
                  ListNode next = curr.next;
                  curr.next = prev;
                  prev = curr;
                  curr = next;
              }
              ListNode oldHead = groupPrev.next;
              groupPrev.next = kth;
              groupPrev = oldHead;
          }
          return dummy.next;
      }''', source='added', optimal=True),
  ],
  ['Start the reversal with prev = groupNext so the group\'s new tail already points onward.', 'Count k nodes before reversing; never reverse a short final group.'])
