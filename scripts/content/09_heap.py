import heapq, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, heap_tree, save

S_ = 'added'

# ---------------------------------------------------------------- Kth Largest Element in a Stream
P('kth-largest-element-in-a-stream', ['heap', 'design'],
  """Design a class that is created with k and an initial list of numbers. Each call add(val) inserts a number into the stream and returns the k-th largest number seen so far.""",
  [('KthLargest(3, [4,5,8,2]); add(3), add(5), add(10), add(9), add(4)', '4, 5, 5, 8, 8')],
  ['1 ≤ k ≤ 10⁴', 'At most 10⁴ calls to add', 'There are always at least k numbers when you query'],
  ['Min-heap of size k'], 'Keep only the k largest numbers in a min-heap. Its smallest element (the top) is exactly the k-th largest overall.',
  [
    A('Sorted list', 'Keep all numbers in a list; on each add, insert and sort, then read index size − k.', 'O(n log n) per add', 'O(n)', '''
      add(val): list.add(val); sort(list)
                return list[len - k]''', '''
      class KthLargest {
          private final List<Integer> list = new ArrayList<>();
          private final int k;

          public KthLargest(int k, int[] nums) {
              this.k = k;
              for (int x : nums) list.add(x);
          }

          public int add(int val) {
              list.add(val);
              Collections.sort(list);
              return list.get(list.size() - k);
          }
      }''', source=S_),
    A('Min-heap of size k', 'Push every number; whenever the heap grows past k, pop the smallest. The top is the answer.', 'O(log k) per add', 'O(k)', '''
      init: push all nums, popping while size > k
      add(val):
        push(val)
        if size > k: pop()
        return top''', '''
      class KthLargest {
          private final PriorityQueue<Integer> heap = new PriorityQueue<>();
          private final int k;

          public KthLargest(int k, int[] nums) {
              this.k = k;
              for (int x : nums) add(x);
          }

          public int add(int val) {
              heap.add(val);
              if (heap.size() > k) heap.poll();
              return heap.peek();
          }
      }''', source=S_, optimal=True),
  ],
  ['Use a MIN-heap: you want quick access to the smallest of the top k, not the overall maximum.', 'The initial list may have fewer than k numbers; only trim when size > k.'])
T('kth-largest-element-in-a-stream', [('C c = new C(3, a(4,5,8,2)); return List.of(c.add(3), c.add(5), c.add(10), c.add(9), c.add(4));', '[4,5,5,8,8]'), ('C c = new C(1, a()); return List.of(c.add(-3), c.add(-2), c.add(-4), c.add(0), c.add(4));', '[-3,-2,-2,0,4]')])

S = Steps(); h = []; k = 3
S.add('Keep a min-heap of the k = 3 largest numbers. Its top is the k-th largest.', heap_tree(h))
for x in [4, 5, 8, 2]:
    heapq.heappush(h, x)
    if len(h) > k:
        out = heapq.heappop(h)
        S.add(f'Init: push {x}; size > 3, so pop the smallest ({out}).', heap_tree(h, {0: 'active'}))
    else:
        S.add(f'Init: push {x}.', heap_tree(h))
for x in [3, 5, 10]:
    heapq.heappush(h, x)
    msg = f'add({x}): push {x}.'
    if len(h) > k:
        out = heapq.heappop(h); msg += f' Pop the smallest ({out}).'
    S.add(msg + f' Top = {h[0]} is the 3rd largest.', heap_tree(h, {0: 'found'}), answer=h[0])
save('kth-largest-element-in-a-stream', 'k = 3, nums = [4,5,8,2]; add 3, 5, 10', S)

# ---------------------------------------------------------------- Last Stone Weight
P('last-stone-weight', ['heap'],
  """You have stones with weights. Each turn, smash the two heaviest together: if they are equal both are destroyed, otherwise the lighter one is destroyed and the heavier loses that much weight. Return the weight of the last stone, or 0 if none remain.""",
  [('stones = [2,7,4,1,8,1]', '1', '8,7 → 1; 4,2 → 2; 2,1 → 1; 1,1 → 0; left with 1.'), ('stones = [1]', '1')],
  ['1 ≤ stones.length ≤ 30', '1 ≤ stones[i] ≤ 1000'],
  ['Max-heap'], 'Every turn needs the two largest values: a max-heap gives them in O(log n) each.',
  [
    A('Sort every turn', 'Sort the list, take the two largest, put the difference back, repeat.', 'O(n² log n)', 'O(n)', '''
      while len(stones) > 1:
        sort(stones)
        y = pop last; x = pop last
        if y != x: stones.add(y - x)
      return stones empty ? 0 : stones[0]''', '''
      public int lastStoneWeight(int[] stones) {
          List<Integer> list = new ArrayList<>();
          for (int s : stones) list.add(s);
          while (list.size() > 1) {
              Collections.sort(list);
              int y = list.remove(list.size() - 1), x = list.remove(list.size() - 1);
              if (y != x) list.add(y - x);
          }
          return list.isEmpty() ? 0 : list.get(0);
      }''', source=S_),
    A('Max-heap', 'Put all stones in a max-heap. Pop two, push back the difference if non-zero, until at most one stone is left.', 'O(n log n)', 'O(n)', '''
      heap = max-heap of stones
      while heap.size > 1:
        y = pop(); x = pop()
        if y != x: push(y - x)
      return heap empty ? 0 : top''', '''
      public int lastStoneWeight(int[] stones) {
          PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
          for (int s : stones) heap.add(s);
          while (heap.size() > 1) {
              int y = heap.poll(), x = heap.poll();
              if (y != x) heap.add(y - x);
          }
          return heap.isEmpty() ? 0 : heap.peek();
      }''', source=S_, optimal=True),
  ],
  ['Java\'s PriorityQueue is a min-heap by default: pass Collections.reverseOrder().', 'Return 0 when the heap ends empty.'])
T('last-stone-weight', [('new C().lastStoneWeight(a(2,7,4,1,8,1))', '1'), ('new C().lastStoneWeight(a(1))', '1'), ('new C().lastStoneWeight(a(3,3))', '0')])

S = Steps(); hp = [-x for x in [2, 7, 4, 1, 8, 1]]; heapq.heapify(hp)
view = lambda m=None: heap_tree([-v for v in hp], m, label='max-heap')
S.add('Put every stone in a max-heap.', view())
while len(hp) > 1:
    y = -heapq.heappop(hp); x = -heapq.heappop(hp)
    if y != x:
        heapq.heappush(hp, -(y - x)); S.add(f'Smash {y} and {x}: push back {y - x}.', view())
    else:
        S.add(f'Smash {y} and {x}: equal, both destroyed.', view())
S.add(f'Last stone: {-hp[0] if hp else 0}.', view({0: 'found'} if hp else None), answer=-hp[0] if hp else 0)
save('last-stone-weight', 'stones = [2,7,4,1,8,1]', S)

# ---------------------------------------------------------------- K Closest Points to Origin
P('k-closest-points-to-origin', ['heap', 'sorting', 'quickselect'],
  """Given points on a plane and an integer k, return the k points closest to the origin (0, 0) by Euclidean distance, in any order.""",
  [('points = [[1,3],[-2,2]], k = 1', '[[-2,2]]', 'Distances² are 10 and 8.'), ('points = [[3,3],[5,-1],[-2,4]], k = 2', '[[3,3],[-2,4]]')],
  ['1 ≤ k ≤ points.length ≤ 10⁴', '-10⁴ ≤ x, y ≤ 10⁴'],
  ['Max-heap of size k'], 'Compare squared distances (no square root needed). Keep the k closest in a max-heap: whenever it grows past k, drop the farthest.',
  [
    A('Sort by distance', 'Sort all points by x² + y² and take the first k.', 'O(n log n)', 'O(n)', '''
      sort points by x*x + y*y
      return first k''', '''
      public int[][] kClosest(int[][] points, int k) {
          int[][] p = points.clone();
          Arrays.sort(p, (a, b) -> Integer.compare(a[0] * a[0] + a[1] * a[1], b[0] * b[0] + b[1] * b[1]));
          return Arrays.copyOfRange(p, 0, k);
      }''', source=S_),
    A('Max-heap of size k', 'Push each point into a max-heap keyed by squared distance; pop when size exceeds k. What remains are the k closest.', 'O(n log k)', 'O(k)', '''
      heap = max-heap by dist
      for p in points:
        push(p)
        if heap.size > k: pop()     // removes the farthest
      return heap contents''', '''
      public int[][] kClosest(int[][] points, int k) {
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> Integer.compare(b[0] * b[0] + b[1] * b[1], a[0] * a[0] + a[1] * a[1]));
          for (int[] p : points) {
              heap.add(p);
              if (heap.size() > k) heap.poll();
          }
          return heap.toArray(new int[0][]);
      }''', source=S_, optimal=True),
    A('Quickselect', 'Partition points by distance around a pivot (like quicksort) until the pivot lands at index k; the first k are the answer.', 'O(n) average, O(n²) worst', 'O(1) extra', '''
      lo = 0, hi = n - 1
      while lo < hi:
        p = partition(lo, hi)        // by distance
        if p == k: break
        if p < k: lo = p + 1 else: hi = p - 1
      return points[0 .. k)''', '''
      public int[][] kClosest(int[][] points, int k) {
          int lo = 0, hi = points.length - 1;
          while (lo < hi) {
              int p = partition(points, lo, hi);
              if (p == k) break;
              if (p < k) lo = p + 1;
              else hi = p - 1;
          }
          return Arrays.copyOfRange(points, 0, k);
      }

      private int dist(int[] p) { return p[0] * p[0] + p[1] * p[1]; }

      private int partition(int[][] pts, int lo, int hi) {
          int pivot = dist(pts[hi]), store = lo;
          for (int i = lo; i < hi; i++) {
              if (dist(pts[i]) < pivot) {
                  int[] t = pts[i]; pts[i] = pts[store]; pts[store] = t;
                  store++;
              }
          }
          int[] t = pts[hi]; pts[hi] = pts[store]; pts[store] = t;
          return store;
      }''', source=S_),
  ],
  ['Compare squared distances; sqrt is slow and adds floating-point error.', 'Use Integer.compare in comparators to avoid overflow on subtraction.'])
T('k-closest-points-to-origin', [('new C().kClosest(new int[][]{{1,3},{-2,2}},1)', '≈[[-2,2]]'), ('new C().kClosest(new int[][]{{3,3},{5,-1},{-2,4}},2)', '≈[[-2,4],[3,3]]'), ('new C().kClosest(new int[][]{{0,1},{1,0}},2)', '≈[[0,1],[1,0]]')])

pts = [(3, 3), (5, -1), (-2, 4), (1, 1)]; k = 2
S = Steps(); hp = []
lbl = lambda p: f'({p[0]},{p[1]}) d²={p[0]**2+p[1]**2}'
view = lambda: st('max-heap by distance² (farthest first)', [lbl(p) for _, p in sorted(hp)], horizontal=True)
S.add('Keep the k = 2 closest points in a max-heap; the farthest is on top so it can be evicted.', arr([f'({x},{y})' for x, y in pts]), view())
for i, p in enumerate(pts):
    heapq.heappush(hp, (-(p[0] ** 2 + p[1] ** 2), p))
    msg = f'Push {lbl(p)}.'
    if len(hp) > k:
        _, out = heapq.heappop(hp); msg += f' Size > 2: evict the farthest, ({out[0]},{out[1]}).'
    S.add(msg, arr([f'({x},{y})' for x, y in pts], {'i': i}, marks={i: 'active'}), view())
S.add('The heap holds the 2 closest points.', view(), text('answer', [[x, y] for _, (x, y) in hp]))
save('k-closest-points-to-origin', 'points = [[3,3],[5,-1],[-2,4],[1,1]], k = 2', S)

# ---------------------------------------------------------------- Kth Largest Element in an Array
P('kth-largest-element-in-an-array', ['heap', 'sorting', 'quickselect'],
  """Given an integer array nums and an integer k, return the k-th largest element (in sorted order, counting duplicates). Can you do it without fully sorting?""",
  [('nums = [3,2,1,5,6,4], k = 2', '5'), ('nums = [3,2,3,1,2,4,5,5,6], k = 4', '4')],
  ['1 ≤ k ≤ nums.length ≤ 10⁵', '-10⁴ ≤ nums[i] ≤ 10⁴'],
  ['Quickselect', 'Min-heap'], 'The k-th largest is the element at index n − k after sorting. Quickselect finds that index by partitioning only the side that contains it.',
  [
    A('Sort', 'Sort and return nums[n − k].', 'O(n log n)', 'O(log n) sort stack', '''
      sort(nums)
      return nums[n - k]''', '''
      public int findKthLargest(int[] nums, int k) {
          Arrays.sort(nums);
          return nums[nums.length - k];
      }''', source=S_),
    A('Min-heap of size k', 'Keep the k largest values in a min-heap; its top is the answer.', 'O(n log k)', 'O(k)', '''
      heap = min-heap
      for x in nums: push(x); if size > k: pop()
      return top''', '''
      public int findKthLargest(int[] nums, int k) {
          PriorityQueue<Integer> heap = new PriorityQueue<>();
          for (int x : nums) {
              heap.add(x);
              if (heap.size() > k) heap.poll();
          }
          return heap.peek();
      }''', source=S_),
    A('Quickselect', 'Partition around a random pivot so smaller values go left. If the pivot lands at index n − k, done; otherwise continue only on the side holding that index.', 'O(n) average, O(n²) worst', 'O(1)', '''
      target = n - k; lo = 0; hi = n - 1
      loop:
        p = partition(lo, hi)        // random pivot
        if p == target: return nums[p]
        if p < target: lo = p + 1 else: hi = p - 1''', '''
      public int findKthLargest(int[] nums, int k) {
          int target = nums.length - k, lo = 0, hi = nums.length - 1;
          Random rnd = new Random(42);
          while (true) {
              int pi = lo + rnd.nextInt(hi - lo + 1);
              swap(nums, pi, hi);
              int pivot = nums[hi], store = lo;
              for (int i = lo; i < hi; i++) if (nums[i] < pivot) swap(nums, i, store++);
              swap(nums, store, hi);
              if (store == target) return nums[store];
              if (store < target) lo = store + 1;
              else hi = store - 1;
          }
      }

      private void swap(int[] a, int i, int j) { int t = a[i]; a[i] = a[j]; a[j] = t; }''', source=S_, optimal=True),
  ],
  ['A random pivot avoids the O(n²) worst case on sorted input.', 'Index n − k in ascending order is the k-th largest.'])
T('kth-largest-element-in-an-array', [('new C().findKthLargest(a(3,2,1,5,6,4),2)', '5'), ('new C().findKthLargest(a(3,2,3,1,2,4,5,5,6),4)', '4'), ('new C().findKthLargest(a(1),1)', '1'), ('new C().findKthLargest(a(2,2,2,2),2)', '2')])

nums = [3, 2, 1, 5, 6, 4]; k = 2; target = len(nums) - k
S = Steps(); lo, hi = 0, len(nums) - 1
S.add(f'The 2nd largest is the value at index n − k = {target} after sorting. Partition until a pivot lands there.', arr(nums, rng=(lo, hi)), target=target)
while True:
    pivot = nums[hi]; store = lo
    for i in range(lo, hi):
        if nums[i] < pivot: nums[i], nums[store] = nums[store], nums[i]; store += 1
    nums[store], nums[hi] = nums[hi], nums[store]
    marks = {i: 'done' for i in range(lo, store)}; marks[store] = 'found' if store == target else 'compare'
    if store == target:
        S.add(f'Pivot {nums[store]} lands at index {store} = target. Answer {nums[store]}.', arr(nums, {'pivot': store}, marks=marks), target=target); break
    S.add(f'Pivot {nums[store]}: smaller values moved left; it lands at index {store}. Target {target} is {"right" if store < target else "left"} of it.', arr(nums, {'pivot': store}, rng=(lo, hi), marks=marks), target=target)
    if store < target: lo = store + 1
    else: hi = store - 1
save('kth-largest-element-in-an-array', 'nums = [3,2,1,5,6,4], k = 2 (last element as pivot)', S)

# ---------------------------------------------------------------- Task Scheduler
P('task-scheduler', ['heap', 'greedy', 'counting'],
  """You have CPU tasks labelled A–Z. Each takes one unit of time, and the same task must wait at least n units before running again (other tasks or idle slots fill the gap). Return the minimum number of time units needed to run all tasks.""",
  [('tasks = ["A","A","A","B","B","B"], n = 2', '8', 'A B idle A B idle A B'), ('tasks = ["A","C","A","B","D","B"], n = 1', '6')],
  ['1 ≤ tasks.length ≤ 10⁴', '0 ≤ n ≤ 100', 'Uppercase letters'],
  ['Greedy', 'Counting'], 'The most frequent task dictates the shape: (maxFreq − 1) blocks of size n + 1, plus one slot for every task tied at maxFreq. If tasks are plentiful there is no idle time, so the answer is max(that, tasks.length).',
  [
    A('Max-heap simulation', 'Each time unit, run the most frequent available task; put it in a cooldown queue with the time it becomes available again.', 'O(answer · log 26)', 'O(26)', '''
      heap = max-heap of counts; queue = (count, readyTime)
      time = 0
      while heap or queue:
        time++
        if heap: c = pop() - 1; if c > 0: queue.add((c, time + n))
        if queue and queue.front.ready == time: push(queue.pop().count)
      return time''', '''
      public int leastInterval(char[] tasks, int n) {
          int[] count = new int[26];
          for (char t : tasks) count[t - 'A']++;
          PriorityQueue<Integer> heap = new PriorityQueue<>(Collections.reverseOrder());
          for (int c : count) if (c > 0) heap.add(c);
          Deque<int[]> cool = new ArrayDeque<>();
          int time = 0;
          while (!heap.isEmpty() || !cool.isEmpty()) {
              time++;
              if (!heap.isEmpty()) {
                  int c = heap.poll() - 1;
                  if (c > 0) cool.add(new int[]{c, time + n});
              }
              if (!cool.isEmpty() && cool.peek()[1] == time) heap.add(cool.poll()[0]);
          }
          return time;
      }''', source=S_),
    A('Counting formula', 'maxFreq = highest count, maxCount = how many tasks have it. Frame = (maxFreq − 1) × (n + 1) + maxCount. Answer = max(frame, tasks.length).', 'O(T)', 'O(26)', '''
      count letters; maxFreq = max count
      maxCount = number of letters with count == maxFreq
      return max(tasks.length, (maxFreq - 1) * (n + 1) + maxCount)''', '''
      public int leastInterval(char[] tasks, int n) {
          int[] count = new int[26];
          int maxFreq = 0;
          for (char t : tasks) maxFreq = Math.max(maxFreq, ++count[t - 'A']);
          int maxCount = 0;
          for (int c : count) if (c == maxFreq) maxCount++;
          return Math.max(tasks.length, (maxFreq - 1) * (n + 1) + maxCount);
      }''', source=S_, optimal=True),
  ],
  ['Take max with tasks.length: with many distinct tasks no idle slot is needed and the formula undercounts.', 'Count every task tied for the max frequency, not just one.'])
T('task-scheduler', [('new C().leastInterval("AAABBB".toCharArray(),2)', '8'), ('new C().leastInterval("ACABDB".toCharArray(),1)', '6'), ('new C().leastInterval("AAABBB".toCharArray(),3)', '10'), ('new C().leastInterval("AAAAAABCDEFG".toCharArray(),2)', '16')])

tasks = 'AAABBB'; n = 2
S = Steps()
S.add('Counts: A = 3, B = 3. maxFreq = 3, and maxCount = 2 tasks share it.', mp('count', [('A', 3), ('B', 3)]), n=n)
frame = [['A', 'B', 'idle'], ['A', 'B', 'idle'], ['A', 'B']]
flat = [x for row in frame for x in row]
S.add(f'Lay out maxFreq − 1 = 2 blocks of size n + 1 = 3, each starting with A, and fill B into the gaps.', arr(flat, marks={i: 'muted' for i, x in enumerate(flat) if x == 'idle'}), n=n)
S.add('Then one final slot per task tied at maxFreq (A and B). Total = (3 − 1) × 3 + 2 = 8.', arr(flat, marks={6: 'good', 7: 'good'}), text('answer', 8))
S.add('Take max(8, tasks.length = 6) = 8. With many distinct tasks the gaps fill completely and the answer would just be tasks.length.', text('answer', 8))
save('task-scheduler', 'tasks = ["A","A","A","B","B","B"], n = 2', S)

# ---------------------------------------------------------------- Design Twitter
P('design-twitter', ['heap', 'design', 'hashing'],
  """Design a simple Twitter: postTweet(userId, tweetId), getNewsFeed(userId) returns the 10 most recent tweet ids from the user and everyone they follow (newest first), follow(followerId, followeeId) and unfollow(followerId, followeeId).""",
  [('postTweet(1,5); getNewsFeed(1); follow(1,2); postTweet(2,6); getNewsFeed(1); unfollow(1,2); getNewsFeed(1)', '[5], [6,5], [5]')],
  ['1 ≤ userId ≤ 500', 'At most 3·10⁴ calls', 'Tweet ids are unique'],
  ['Heap (k-way merge)', 'Hashing'], 'Give each tweet a global timestamp. A user\'s feed is a k-way merge of the tweet lists of themselves and everyone they follow: a max-heap holding each list\'s newest unread tweet yields the 10 newest.',
  [
    A('Collect all and sort', 'Gather every tweet of the user and their followees, sort by time descending, take 10.', 'getNewsFeed O(N log N)', 'O(N)', '''
      feed = tweets of user and of everyone they follow
      sort feed by time desc
      return first 10 ids''', '''
      class Twitter {
          private int time = 0;
          private final Map<Integer, List<int[]>> tweets = new HashMap<>();
          private final Map<Integer, Set<Integer>> follows = new HashMap<>();

          public void postTweet(int userId, int tweetId) {
              tweets.computeIfAbsent(userId, k -> new ArrayList<>()).add(new int[]{time++, tweetId});
          }

          public List<Integer> getNewsFeed(int userId) {
              List<int[]> all = new ArrayList<>(tweets.getOrDefault(userId, List.of()));
              for (int f : follows.getOrDefault(userId, Set.of())) if (f != userId) all.addAll(tweets.getOrDefault(f, List.of()));
              all.sort((a, b) -> b[0] - a[0]);
              List<Integer> res = new ArrayList<>();
              for (int i = 0; i < Math.min(10, all.size()); i++) res.add(all.get(i)[1]);
              return res;
          }

          public void follow(int followerId, int followeeId) {
              follows.computeIfAbsent(followerId, k -> new HashSet<>()).add(followeeId);
          }

          public void unfollow(int followerId, int followeeId) {
              follows.getOrDefault(followerId, new HashSet<>()).remove(followeeId);
          }
      }''', source=S_),
    A('Max-heap k-way merge', 'Each user keeps tweets in post order. For a feed, push each relevant user\'s newest tweet (time, id, user, index) into a max-heap; pop the newest, then push that user\'s next older tweet. Stop after 10.', 'getNewsFeed O(F + 10 log F)', 'O(F)', '''
      heap = max-heap by time
      for u in {user} ∪ following(user):
        if u has tweets: push (last tweet of u, index)
      while heap and len(res) < 10:
        (t, id, u, i) = pop(); res.add(id)
        if i > 0: push (tweets[u][i-1], i-1)''', '''
      class Twitter {
          private int time = 0;
          private final Map<Integer, List<int[]>> tweets = new HashMap<>();
          private final Map<Integer, Set<Integer>> follows = new HashMap<>();

          public void postTweet(int userId, int tweetId) {
              tweets.computeIfAbsent(userId, k -> new ArrayList<>()).add(new int[]{time++, tweetId});
          }

          public List<Integer> getNewsFeed(int userId) {
              // heap entries: {time, tweetId, userId, index}
              PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> b[0] - a[0]);
              Set<Integer> users = new HashSet<>(follows.getOrDefault(userId, Set.of()));
              users.add(userId);
              for (int u : users) {
                  List<int[]> list = tweets.get(u);
                  if (list != null && !list.isEmpty()) {
                      int i = list.size() - 1;
                      heap.add(new int[]{list.get(i)[0], list.get(i)[1], u, i});
                  }
              }
              List<Integer> res = new ArrayList<>();
              while (!heap.isEmpty() && res.size() < 10) {
                  int[] top = heap.poll();
                  res.add(top[1]);
                  if (top[3] > 0) {
                      int[] prev = tweets.get(top[2]).get(top[3] - 1);
                      heap.add(new int[]{prev[0], prev[1], top[2], top[3] - 1});
                  }
              }
              return res;
          }

          public void follow(int followerId, int followeeId) {
              follows.computeIfAbsent(followerId, k -> new HashSet<>()).add(followeeId);
          }

          public void unfollow(int followerId, int followeeId) {
              Set<Integer> s = follows.get(followerId);
              if (s != null) s.remove(followeeId);
          }
      }''', source=S_, optimal=True),
  ],
  ['A user always sees their own tweets, even without following themselves.', 'unfollow on someone not followed must not crash.', 'Use a global counter for time; tweet ids are not ordered.'])
T('design-twitter', [('C t = new C(); t.postTweet(1,5); List<Integer> a = t.getNewsFeed(1); t.follow(1,2); t.postTweet(2,6); List<Integer> b = t.getNewsFeed(1); t.unfollow(1,2); return List.of(a, b, t.getNewsFeed(1));', '[[5],[6,5],[5]]'),
                     ('C t = new C(); for (int i = 0; i < 12; i++) t.postTweet(1, i); t.follow(2,1); t.unfollow(2,3); return t.getNewsFeed(2);', '[11,10,9,8,7,6,5,4,3,2]')])

S = Steps()
S.add('User 1 follows 2 and 3. Each user\'s tweets are stored oldest → newest with a global time.', mp('tweets (time:id)', [('user 1', '0:a, 4:e'), ('user 2', '1:b, 3:d'), ('user 3', '2:c, 5:f')]))
feed = []; heap = [(-4, 'e', 1, 1), (-3, 'd', 2, 1), (-5, 'f', 3, 1)]; data = {1: [(0, 'a'), (4, 'e')], 2: [(1, 'b'), (3, 'd')], 3: [(2, 'c'), (5, 'f')]}
heapq.heapify(heap)
hv = lambda: st('max-heap (newest first)', [f'{-t}:{tid} (u{u})' for t, tid, u, i in sorted(heap)], marks={0: 'active'}, horizontal=True)
S.add('Push each user\'s newest tweet into a max-heap by time.', hv(), text('feed', feed))
while heap and len(feed) < 6:
    t, tid, u, i = heapq.heappop(heap); feed.append(tid)
    msg = f'Pop the newest: {tid} (time {-t}).'
    if i > 0:
        pt, pid = data[u][i - 1]; heapq.heappush(heap, (-pt, pid, u, i - 1)); msg += f' Push user {u}\'s next older tweet, {pid}.'
    S.add(msg, hv(), text('feed', feed))
save('design-twitter', 'user 1 follows 2 and 3; 6 tweets in total', S)

# ---------------------------------------------------------------- Find Median from Data Stream
P('find-median-from-data-stream', ['heap', 'design'],
  """Design MedianFinder with addNum(num), which adds a number from a stream, and findMedian(), which returns the median of all numbers so far (the average of the two middle values when the count is even).""",
  [('addNum(1), addNum(2), findMedian(), addNum(3), findMedian()', '1.5, 2.0')],
  ['-10⁵ ≤ num ≤ 10⁵', 'findMedian is only called on a non-empty stream', 'At most 5·10⁴ calls'],
  ['Two heaps'], 'Split the numbers into a lower half (max-heap) and an upper half (min-heap) of equal size, or with the lower half one bigger. The median sits on the tops.',
  [
    A('Sorted list with insertion', 'Keep a sorted list; binary-search the insert position. Median is read from the middle.', 'addNum O(n), findMedian O(1)', 'O(n)', '''
      addNum(x): insert x at its sorted position (binary search)
      findMedian: n odd ? list[n/2] : (list[n/2-1] + list[n/2]) / 2''', '''
      class MedianFinder {
          private final List<Integer> list = new ArrayList<>();

          public void addNum(int num) {
              int lo = 0, hi = list.size();
              while (lo < hi) {
                  int mid = (lo + hi) / 2;
                  if (list.get(mid) < num) lo = mid + 1;
                  else hi = mid;
              }
              list.add(lo, num);
          }

          public double findMedian() {
              int n = list.size();
              return n % 2 == 1 ? list.get(n / 2) : (list.get(n / 2 - 1) + list.get(n / 2)) / 2.0;
          }
      }''', source=S_),
    A('Two heaps', 'small = max-heap (lower half), large = min-heap (upper half). Add to small, move small\'s top to large, and if large gets bigger move its top back. Median = small.top, or the average of both tops.', 'addNum O(log n), findMedian O(1)', 'O(n)', '''
      addNum(x):
        small.push(x)
        large.push(small.pop())         // keeps every small ≤ every large
        if large.size > small.size: small.push(large.pop())
      findMedian:
        if small.size > large.size: return small.top
        return (small.top + large.top) / 2''', '''
      class MedianFinder {
          private final PriorityQueue<Integer> small = new PriorityQueue<>(Collections.reverseOrder());
          private final PriorityQueue<Integer> large = new PriorityQueue<>();

          public void addNum(int num) {
              small.add(num);
              large.add(small.poll());
              if (large.size() > small.size()) small.add(large.poll());
          }

          public double findMedian() {
              if (small.size() > large.size()) return small.peek();
              return (small.peek() + large.peek()) / 2.0;
          }
      }''', source=S_, optimal=True),
  ],
  ['Always route the new number through small then large, or the halves can get out of order.', 'Divide by 2.0 for the even case.', 'Follow-up: if all numbers are in [0, 100], a counting array gives O(1) adds.'])
T('find-median-from-data-stream', [('C m = new C(); m.addNum(1); m.addNum(2); double a = m.findMedian(); m.addNum(3); return List.of(a, m.findMedian());', '[1.5,2.0]'), ('C m = new C(); m.addNum(-1); double a = m.findMedian(); m.addNum(-2); double b = m.findMedian(); m.addNum(-3); return List.of(a, b, m.findMedian());', '[-1.0,-1.5,-2.0]')])

S = Steps(); small = []; large = []
view = lambda: (st('small (max-heap, lower half)', sorted(-x for x in small), marks={len(small) - 1: 'active'} if small else None),
                st('large (min-heap, upper half)', sorted(large, reverse=True), marks={len(large) - 1: 'active'} if large else None))
S.add('Lower half in a max-heap, upper half in a min-heap. Their tops are the middle values.', *view())
for x in [5, 15, 1, 3, 8]:
    heapq.heappush(small, -x); moved = -heapq.heappop(small); heapq.heappush(large, moved)
    msg = f'addNum({x}): push to small, move small\'s top ({moved}) to large'
    if len(large) > len(small):
        back = heapq.heappop(large); heapq.heappush(small, -back); msg += f', large is bigger so move {back} back'
    med = -small[0] if len(small) > len(large) else (-small[0] + large[0]) / 2
    S.add(msg + f'. Median = {med}.', *view(), median=med)
save('find-median-from-data-stream', 'add 5, 15, 1, 3, 8', S)
