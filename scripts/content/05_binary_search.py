from lib import A, P

P('binary-search', ['binary-search'],
  """Given a sorted (ascending) array of distinct integers and a target, return the target's index, or -1 if it isn't there. Must run in O(log n).""",
  [('nums = [-1,0,3,5,9,12], target = 9', '4'), ('nums = [-1,0,3,5,9,12], target = 2', '-1')],
  ['1 ≤ nums.length ≤ 10⁴', 'Sorted ascending, all values unique'],
  ['Binary search'], 'Compare the middle element with the target and throw away the half that cannot contain it.',
  [
    A('Linear scan', 'Check every element.', 'O(n)', 'O(1)', '''
      for i in 0..n-1:
        if nums[i] == target: return i
      return -1''', '''
      public int search(int[] nums, int target) {
          for (int i = 0; i < nums.length; i++) if (nums[i] == target) return i;
          return -1;
      }''', source='added'),
    A('Binary search', 'low = 0, high = n−1. While low ≤ high: mid = low + (high−low)/2; equal → return; smaller → low = mid+1; bigger → high = mid−1.', 'O(log n)', 'O(1)', '''
      low = 0, high = n - 1
      while low <= high:
        mid = low + (high - low) / 2
        if nums[mid] == target: return mid
        if nums[mid] < target: low = mid + 1
        else: high = mid - 1
      return -1''', '''
      public int search(int[] nums, int target) {
          int low = 0, high = nums.length - 1;
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (nums[mid] == target) return mid;
              if (nums[mid] < target) low = mid + 1;
              else high = mid - 1;
          }
          return -1;
      }''', optimal=True),
  ],
  ['mid = low + (high − low) / 2 avoids int overflow of (low + high).', 'Loop condition is low <= high; with < you miss single-element ranges.'])

P('search-a-2d-matrix', ['binary-search', 'matrix'],
  """Given an m×n matrix where each row is sorted and each row's first value is greater than the previous row's last value, return whether target is in the matrix, in O(log(m·n)).""",
  [('matrix = [[1,3,5,7],[10,11,16,20],[23,30,34,60]], target = 3', 'true'), ('same matrix, target = 13', 'false')],
  ['1 ≤ m, n ≤ 100', 'Rows sorted; each row starts above the previous row\'s end'],
  ['Binary search'], 'Read row by row, the matrix is one sorted array of length m·n. Binary search an index and convert it: row = mid / n, col = mid % n.',
  [
    A('Brute force', 'Scan every cell.', 'O(m · n)', 'O(1)', '''
      for each cell: if cell == target: return true
      return false''', '''
      public boolean searchMatrix(int[][] matrix, int target) {
          for (int[] row : matrix)
              for (int x : row) if (x == target) return true;
          return false;
      }'''),
    A('Staircase from the top-right', 'Start at the top-right corner. Too big → move left (the whole column below is bigger); too small → move down (the whole row to the left is smaller).', 'O(m + n)', 'O(1)', '''
      r = 0, c = n - 1
      while r < m and c >= 0:
        if matrix[r][c] == target: return true
        if matrix[r][c] > target: c--
        else: r++
      return false''', '''
      public boolean searchMatrix(int[][] matrix, int target) {
          int r = 0, c = matrix[0].length - 1;
          while (r < matrix.length && c >= 0) {
              if (matrix[r][c] == target) return true;
              if (matrix[r][c] > target) c--;
              else r++;
          }
          return false;
      }''', source='added'),
    A('Binary search twice', 'First binary-search the first column to find the row whose range contains target (target ≤ last element of the row), then binary-search inside that row.', 'O(log m + log n)', 'O(1)', '''
      // find the row
      low = 0, high = m-1, row = -1
      while low <= high:
        mid = (low+high)/2
        if target < matrix[mid][0]: high = mid-1
        else if target > matrix[mid][n-1]: low = mid+1
        else: row = mid; break
      if row == -1: return false
      binary search target in matrix[row]''', '''
      public boolean searchMatrix(int[][] matrix, int target) {
          int m = matrix.length, n = matrix[0].length;
          int low = 0, high = m - 1, row = -1;
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (target < matrix[mid][0]) high = mid - 1;
              else if (target > matrix[mid][n - 1]) low = mid + 1;
              else { row = mid; break; }
          }
          if (row == -1) return false;
          low = 0;
          high = n - 1;
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (matrix[row][mid] == target) return true;
              if (matrix[row][mid] < target) low = mid + 1;
              else high = mid - 1;
          }
          return false;
      }'''),
    A('Flattened binary search', 'Treat indices 0..m·n−1 as one sorted array; map mid to (mid / n, mid % n).', 'O(log(m · n))', 'O(1)', '''
      low = 0, high = m*n - 1
      while low <= high:
        mid = (low + high) / 2
        v = matrix[mid / n][mid % n]
        if v == target: return true
        if v < target: low = mid + 1 else: high = mid - 1
      return false''', '''
      public boolean searchMatrix(int[][] matrix, int target) {
          int m = matrix.length, n = matrix[0].length;
          int low = 0, high = m * n - 1;
          while (low <= high) {
              int mid = low + (high - low) / 2;
              int v = matrix[mid / n][mid % n];
              if (v == target) return true;
              if (v < target) low = mid + 1;
              else high = mid - 1;
          }
          return false;
      }''', optimal=True),
  ],
  ['Divide and mod by the number of COLUMNS (n), not rows.', 'log m + log n equals log(m·n), so both binary search versions are equally fast; the flat one is shorter.'])

P('koko-eating-bananas', ['binary-search'],
  """Koko has piles of bananas and h hours. Each hour she picks one pile and eats up to k bananas from it (if the pile has fewer, she finishes it and waits). Return the smallest integer speed k that lets her finish all piles within h hours.""",
  [('piles = [3,6,7,11], h = 8', '4'), ('piles = [30,11,23,4,20], h = 5', '30')],
  ['1 ≤ piles.length ≤ 10⁴', 'piles.length ≤ h ≤ 10⁹', '1 ≤ piles[i] ≤ 10⁹'],
  ['Binary search on the answer'], 'Hours needed only go down as k goes up, so binary-search k between 1 and max(piles) for the smallest speed whose total hours ≤ h.',
  [
    A('Try every speed', 'Increase k from 1 until the hours needed fit in h.', 'O(max(p) · n)', 'O(1)', '''
      for k in 1..max(piles):
        if hours(k) <= h: return k''', '''
      public int minEatingSpeed(int[] piles, int h) {
          int max = 0;
          for (int p : piles) max = Math.max(max, p);
          for (int k = 1; k <= max; k++) if (hours(piles, k) <= h) return k;
          return max;
      }

      private long hours(int[] piles, int k) {
          long total = 0;
          for (int p : piles) total += (p + k - 1) / k;
          return total;
      }''', source='added'),
    A('Binary search on speed', 'low = 1, high = max pile. If hours(mid) ≤ h, mid works, so try slower (high = mid−1); else go faster (low = mid+1). Return low.', 'O(n log max(p))', 'O(1)', '''
      low = 1, high = max(piles)
      while low <= high:
        mid = low + (high - low) / 2
        if hours(mid) <= h: high = mid - 1
        else: low = mid + 1
      return low

      hours(k) = sum of ceil(p / k) = (p + k - 1) / k''', '''
      public int minEatingSpeed(int[] piles, int h) {
          int low = 1, high = 0;
          for (int p : piles) high = Math.max(high, p);
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (hours(piles, mid) <= h) high = mid - 1;
              else low = mid + 1;
          }
          return low;
      }

      private long hours(int[] piles, int k) {
          long total = 0;
          for (int p : piles) total += (p + k - 1) / k; // ceil(p / k)
          return total;
      }''', optimal=True),
  ],
  ['Sum the hours in a long: piles up to 10⁹ with k = 1 overflows int.', 'Return low: when the loop ends, low is the first speed that works.', 'Ceil trick: (p + k − 1) / k.'])

P('find-minimum-in-rotated-sorted-array', ['binary-search'],
  """A sorted array of unique values was rotated some number of times (e.g. [0,1,2,4,5,6,7] → [4,5,6,7,0,1,2]). Return its minimum element in O(log n).""",
  [('nums = [3,4,5,1,2]', '1'), ('nums = [4,5,6,7,0,1,2]', '0'), ('nums = [11,13,15,17]', '11')],
  ['1 ≤ n ≤ 5000', 'All values unique; rotated 1 to n times'],
  ['Binary search'], 'At least one half around mid is sorted. The smallest value of a sorted half is its first element; record it and search the other half.',
  [
    A('Linear scan', 'Track the minimum over the whole array.', 'O(n)', 'O(1)', '''
      return min(nums)''', '''
      public int findMin(int[] nums) {
          int min = nums[0];
          for (int x : nums) min = Math.min(min, x);
          return min;
      }''', source='added'),
    A('Binary search on the sorted half', 'If nums[low] ≤ nums[mid], the left half is sorted: its min is nums[low], so record it and search right. Otherwise the right half is sorted: record nums[mid] and search left.', 'O(log n)', 'O(1)', '''
      low = 0, high = n - 1, ans = nums[0]
      while low <= high:
        mid = (low + high) / 2
        if nums[low] <= nums[mid]:     // left half sorted
          ans = min(ans, nums[low]); low = mid + 1
        else:                           // right half sorted
          ans = min(ans, nums[mid]); high = mid - 1
      return ans''', '''
      public int findMin(int[] nums) {
          int low = 0, high = nums.length - 1, ans = nums[0];
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (nums[low] <= nums[mid]) {
                  ans = Math.min(ans, nums[low]);
                  low = mid + 1;
              } else {
                  ans = Math.min(ans, nums[mid]);
                  high = mid - 1;
              }
          }
          return ans;
      }''', optimal=True),
  ],
  ['Use <= in nums[low] <= nums[mid]: when low == mid the left "half" is one element and still sorted.', 'An array rotated n times is just sorted; the code handles it with no special case.'])

P('search-in-rotated-sorted-array', ['binary-search'],
  """A sorted array of distinct integers was rotated at an unknown pivot. Given the rotated array and a target, return the target's index or -1, in O(log n).""",
  [('nums = [4,5,6,7,0,1,2], target = 0', '4'), ('nums = [4,5,6,7,0,1,2], target = 3', '-1'), ('nums = [1], target = 0', '-1')],
  ['1 ≤ n ≤ 5000', 'All values distinct'],
  ['Binary search'], 'One side of mid is always sorted. Check whether the target lies inside that sorted side\'s range; if yes search there, else search the other side.',
  [
    A('Linear scan', 'Check every element.', 'O(n)', 'O(1)', '''
      for i in 0..n-1: if nums[i] == target: return i
      return -1''', '''
      public int search(int[] nums, int target) {
          for (int i = 0; i < nums.length; i++) if (nums[i] == target) return i;
          return -1;
      }''', source='added'),
    A('Find the pivot, then binary search', 'First binary-search the index of the minimum (the rotation point). Both sides of it are sorted: pick the side whose range holds the target and run a normal binary search there.', 'O(log n)', 'O(1)', '''
      lo = 0, hi = n - 1
      while lo < hi:                 // find the minimum's index
        mid = (lo + hi) / 2
        if nums[mid] > nums[hi]: lo = mid + 1 else: hi = mid
      pivot = lo
      if target in nums[pivot .. n-1] range: search there
      else: search nums[0 .. pivot-1]''', '''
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
      }''', source='added'),
    A('Binary search on the sorted half', 'If nums[low] ≤ nums[mid], the left half is sorted: go left when nums[low] ≤ target < nums[mid], else right. Otherwise the right half is sorted: go right when nums[mid] < target ≤ nums[high], else left.', 'O(log n)', 'O(1)', '''
      low = 0, high = n - 1
      while low <= high:
        mid = (low + high) / 2
        if nums[mid] == target: return mid
        if nums[low] <= nums[mid]:           // left sorted
          if nums[low] <= target < nums[mid]: high = mid - 1
          else: low = mid + 1
        else:                                 // right sorted
          if nums[mid] < target <= nums[high]: low = mid + 1
          else: high = mid - 1
      return -1''', '''
      public int search(int[] nums, int target) {
          int low = 0, high = nums.length - 1;
          while (low <= high) {
              int mid = low + (high - low) / 2;
              if (nums[mid] == target) return mid;
              if (nums[low] <= nums[mid]) {
                  if (nums[low] <= target && target < nums[mid]) high = mid - 1;
                  else low = mid + 1;
              } else {
                  if (nums[mid] < target && target <= nums[high]) low = mid + 1;
                  else high = mid - 1;
              }
          }
          return -1;
      }''', optimal=True),
  ],
  ['The range checks must include the sorted half\'s outer boundary (nums[low] or nums[high]).', 'Decide which half is sorted first, then ask whether the target is inside it.'])

P('time-based-key-value-store', ['binary-search', 'design', 'hashing'],
  """Design TimeMap: set(key, value, timestamp) stores a value at a time, and get(key, timestamp) returns the value set for key at the largest timestamp ≤ the given one, or "" if none. Timestamps passed to set are strictly increasing.""",
  [('set("foo","bar",1), get("foo",1), get("foo",3), set("foo","bar2",4), get("foo",4), get("foo",5)', '"bar", "bar", "bar2", "bar2"')],
  ['1 ≤ timestamp ≤ 10⁷', 'set timestamps are strictly increasing', 'At most 2·10⁵ calls'],
  ['Binary search', 'Hashing'], 'Each key\'s list of (timestamp, value) is appended in increasing time order, so it is already sorted: binary-search for the floor of the asked timestamp.',
  [
    A('Map + linear scan', 'Store a list per key; get scans backwards for the first timestamp ≤ t.', 'set O(1), get O(n)', 'O(n)', '''
      set: map[key].append((t, value))
      get: for entry in reverse(map[key]):
             if entry.t <= t: return entry.value
           return ""''', '''
      class TimeMap {
          private final Map<String, List<Object[]>> map = new HashMap<>();

          public void set(String key, String value, int timestamp) {
              map.computeIfAbsent(key, k -> new ArrayList<>()).add(new Object[]{timestamp, value});
          }

          public String get(String key, int timestamp) {
              List<Object[]> list = map.getOrDefault(key, List.of());
              for (int i = list.size() - 1; i >= 0; i--)
                  if ((int) list.get(i)[0] <= timestamp) return (String) list.get(i)[1];
              return "";
          }
      }''', source='added'),
    A('Map of TreeMaps', 'Store each key\'s history in a TreeMap<time, value>; floorEntry(t) returns the latest entry at or before t. Works even if set times are not increasing.', 'set O(log n), get O(log n)', 'O(n)', '''
      set(key, v, t): map[key].put(t, v)
      get(key, t): e = map[key].floorEntry(t)
                   return e ? e.value : ""''', '''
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
      }''', source='added'),
    A('Map + binary search for the floor', 'Binary-search the key\'s list: exact match returns; a smaller timestamp is a candidate (record it, go right); a bigger one goes left.', 'set O(1), get O(log n)', 'O(n)', '''
      get(key, t):
        arr = map[key] or return ""
        low = 0, high = len(arr) - 1, res = ""
        while low <= high:
          mid = (low + high) / 2
          if arr[mid].time == t: return arr[mid].value
          if arr[mid].time < t: res = arr[mid].value; low = mid + 1
          else: high = mid - 1
        return res''', '''
      class TimeMap {
          private record Data(int time, String value) {}
          private final Map<String, List<Data>> map = new HashMap<>();

          public void set(String key, String value, int timestamp) {
              map.computeIfAbsent(key, k -> new ArrayList<>()).add(new Data(timestamp, value));
          }

          public String get(String key, int timestamp) {
              List<Data> arr = map.get(key);
              if (arr == null) return "";
              int low = 0, high = arr.size() - 1;
              String res = "";
              while (low <= high) {
                  int mid = low + (high - low) / 2;
                  Data d = arr.get(mid);
                  if (d.time() == timestamp) return d.value();
                  if (d.time() < timestamp) {
                      res = d.value();
                      low = mid + 1;
                  } else high = mid - 1;
              }
              return res;
          }
      }''', optimal=True),
  ],
  ['The guarantee that set timestamps increase is what makes the list sorted; without it you would need a TreeMap (floorEntry).', 'A key that does not exist returns "", not null.'])

P('median-of-two-sorted-arrays', ['binary-search', 'divide-and-conquer'],
  """Given two sorted arrays nums1 (size m) and nums2 (size n), return the median of all their elements combined, in O(log(m + n)).""",
  [('nums1 = [1,3], nums2 = [2]', '2.0'), ('nums1 = [1,2], nums2 = [3,4]', '2.5', '(2 + 3) / 2')],
  ['0 ≤ m, n ≤ 1000', '1 ≤ m + n ≤ 2000'],
  ['Binary search on a partition'], 'Cut both arrays so the left parts together hold half the elements and every left value ≤ every right value. Binary-search the cut position in the shorter array; the other cut follows.',
  [
    A('Merge', 'Merge the two arrays like merge sort, stopping at the middle.', 'O(m + n)', 'O(m + n)', '''
      merged = merge(nums1, nums2)
      if len odd: return merged[len/2]
      return (merged[len/2 - 1] + merged[len/2]) / 2''', '''
      public double findMedianSortedArrays(int[] a, int[] b) {
          int m = a.length, n = b.length, i = 0, j = 0, k = 0;
          int[] merged = new int[m + n];
          while (i < m || j < n) {
              if (j == n || (i < m && a[i] <= b[j])) merged[k++] = a[i++];
              else merged[k++] = b[j++];
          }
          int len = m + n;
          if (len % 2 == 1) return merged[len / 2];
          return (merged[len / 2 - 1] + merged[len / 2]) / 2.0;
      }''', source='added'),
    A('Binary search the partition', 'Let a be the shorter array. Binary-search i (elements taken from a); j = half − i from b. Valid when aLeft ≤ bRight and bLeft ≤ aRight. Median comes from max of the lefts and min of the rights.', 'O(log min(m, n))', 'O(1)', '''
      ensure a is shorter; half = (m + n + 1) / 2
      low = 0, high = m
      while low <= high:
        i = (low + high) / 2; j = half - i
        aL = i>0 ? a[i-1] : -inf;  aR = i<m ? a[i] : +inf
        bL = j>0 ? b[j-1] : -inf;  bR = j<n ? b[j] : +inf
        if aL <= bR and bL <= aR:
          if (m+n) odd: return max(aL, bL)
          return (max(aL, bL) + min(aR, bR)) / 2
        if aL > bR: high = i - 1 else: low = i + 1''', '''
      public double findMedianSortedArrays(int[] a, int[] b) {
          if (a.length > b.length) return findMedianSortedArrays(b, a);
          int m = a.length, n = b.length, half = (m + n + 1) / 2;
          int low = 0, high = m;
          while (low <= high) {
              int i = (low + high) / 2, j = half - i;
              int aL = i > 0 ? a[i - 1] : Integer.MIN_VALUE;
              int aR = i < m ? a[i] : Integer.MAX_VALUE;
              int bL = j > 0 ? b[j - 1] : Integer.MIN_VALUE;
              int bR = j < n ? b[j] : Integer.MAX_VALUE;
              if (aL <= bR && bL <= aR) {
                  if ((m + n) % 2 == 1) return Math.max(aL, bL);
                  return (Math.max(aL, bL) + (double) Math.min(aR, bR)) / 2.0;
              }
              if (aL > bR) high = i - 1;
              else low = i + 1;
          }
          return 0;
      }''', source='added', optimal=True),
  ],
  ['Binary-search the shorter array, or j can go negative.', 'Use ±infinity sentinels when a cut sits at an array edge.', 'Divide by 2.0, not 2, for the even case.'])
