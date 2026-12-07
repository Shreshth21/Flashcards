from lib import A, P

P('valid-palindrome', ['two-pointers', 'string'],
  """A phrase is a palindrome if, after lowercasing and removing every non-alphanumeric character, it reads the same forwards and backwards. Given a string s, return whether it is a palindrome.""",
  [('s = "A man, a plan, a canal: Panama"', 'true', '"amanaplanacanalpanama"'), ('s = "race a car"', 'false'), ('s = " "', 'true', 'Empty after cleaning.')],
  ['1 ≤ s.length ≤ 2·10⁵', 'Printable ASCII characters'],
  ['Two pointers'], 'Walk inward from both ends, skipping characters that are not letters or digits, and compare lowercase versions.',
  [
    A('Clean, reverse and compare', 'Build a cleaned lowercase string, reverse it, and compare.', 'O(n)', 'O(n)', '''
      clean = lowercase letters/digits of s
      return clean == reverse(clean)''', '''
      public boolean isPalindrome(String s) {
          StringBuilder sb = new StringBuilder();
          for (char c : s.toCharArray())
              if (Character.isLetterOrDigit(c)) sb.append(Character.toLowerCase(c));
          String clean = sb.toString();
          return clean.equals(sb.reverse().toString());
      }'''),
    A('Two pointers', 'l from the start, r from the end. Skip non-alphanumerics on each side, compare lowercase chars, move both inward.', 'O(n)', 'O(1)', '''
      l = 0, r = n - 1
      while l < r:
        while l < r and !alnum(s[l]): l++
        while l < r and !alnum(s[r]): r--
        if lower(s[l]) != lower(s[r]): return false
        l++, r--
      return true''', '''
      public boolean isPalindrome(String s) {
          int l = 0, r = s.length() - 1;
          while (l < r) {
              while (l < r && !Character.isLetterOrDigit(s.charAt(l))) l++;
              while (l < r && !Character.isLetterOrDigit(s.charAt(r))) r--;
              if (Character.toLowerCase(s.charAt(l)) != Character.toLowerCase(s.charAt(r))) return false;
              l++;
              r--;
          }
          return true;
      }''', optimal=True),
  ],
  ['Keep l < r inside the skip loops, or a string of only punctuation runs out of bounds.', 'Digits count as alphanumeric: "0P" is not a palindrome.'])

P('two-sum-ii-input-array-is-sorted', ['two-pointers', 'binary-search'],
  """Given a 1-indexed array of integers sorted in non-decreasing order, find two numbers that add up to target and return their indices [index1, index2] with index1 < index2. Exactly one solution exists; use only O(1) extra space.""",
  [('numbers = [2,7,11,15], target = 9', '[1,2]'), ('numbers = [2,3,4], target = 6', '[1,3]')],
  ['2 ≤ numbers.length ≤ 3·10⁴', 'Sorted non-decreasing', 'Answer is 1-indexed'],
  ['Two pointers'], 'The array is sorted: if the sum is too big, the right pointer must move left; if too small, the left pointer must move right.',
  [
    A('Binary search for the complement', 'For each i, binary-search target − nums[i] in the part after i.', 'O(n log n)', 'O(1)', '''
      for i in 0..n-1:
        j = binarySearch(nums, i+1, n-1, target - nums[i])
        if j != -1: return [i+1, j+1]''', '''
      public int[] twoSum(int[] nums, int target) {
          for (int i = 0; i < nums.length; i++) {
              int lo = i + 1, hi = nums.length - 1, want = target - nums[i];
              while (lo <= hi) {
                  int mid = lo + (hi - lo) / 2;
                  if (nums[mid] == want) return new int[]{i + 1, mid + 1};
                  if (nums[mid] < want) lo = mid + 1; else hi = mid - 1;
              }
          }
          return new int[0];
      }'''),
    A('HashMap', 'Same as Two Sum I: map complement → index. Ignores the sorting and uses O(n) space, which breaks the constraint.', 'O(n)', 'O(n)', '''
      need = map
      for i in 0..n-1:
        if nums[i] in need: return [need[nums[i]]+1, i+1]
        need[target - nums[i]] = i''', '''
      public int[] twoSum(int[] nums, int target) {
          Map<Integer, Integer> need = new HashMap<>();
          for (int i = 0; i < nums.length; i++) {
              if (need.containsKey(nums[i])) return new int[]{need.get(nums[i]) + 1, i + 1};
              need.put(target - nums[i], i);
          }
          return new int[0];
      }'''),
    A('Two pointers', 'l = 0, r = n−1. Sum too big → r−−; too small → l++; equal → done.', 'O(n)', 'O(1)', '''
      l = 0, r = n - 1
      while l < r:
        sum = nums[l] + nums[r]
        if sum == target: return [l+1, r+1]
        if sum > target: r-- else: l++''', '''
      public int[] twoSum(int[] nums, int target) {
          int l = 0, r = nums.length - 1;
          while (l < r) {
              int sum = nums[l] + nums[r];
              if (sum == target) return new int[]{l + 1, r + 1};
              if (sum > target) r--;
              else l++;
          }
          return new int[0];
      }''', optimal=True),
  ],
  ['Indices are 1-based in the answer.', 'Use if / else if: with three separate ifs, the pointers can move twice in one iteration.'])

P('3sum', ['two-pointers', 'sorting'],
  """Given an integer array nums, return all unique triplets [a, b, c] (from different indices) with a + b + c = 0. The result must not contain duplicate triplets.""",
  [('nums = [-1,0,1,2,-1,-4]', '[[-1,-1,2],[-1,0,1]]'), ('nums = [0,1,1]', '[]'), ('nums = [0,0,0]', '[[0,0,0]]')],
  ['3 ≤ nums.length ≤ 3000', '-10⁵ ≤ nums[i] ≤ 10⁵'],
  ['Sorting', 'Two pointers'], 'Sort. Fix nums[i], then solve Two Sum II on the rest with two pointers for target −nums[i]. Skip equal values to avoid duplicate triplets.',
  [
    A('Brute force', 'Try every triple, store sorted triplets in a set to dedupe.', 'O(n³)', 'O(k) for the set', '''
      res = set
      for i < j < k:
        if nums[i]+nums[j]+nums[k] == 0: res.add(sorted triple)
      return list(res)''', '''
      public List<List<Integer>> threeSum(int[] nums) {
          Set<List<Integer>> res = new HashSet<>();
          int n = nums.length;
          for (int i = 0; i < n; i++)
              for (int j = i + 1; j < n; j++)
                  for (int k = j + 1; k < n; k++)
                      if (nums[i] + nums[j] + nums[k] == 0) {
                          List<Integer> t = Arrays.asList(nums[i], nums[j], nums[k]);
                          Collections.sort(t);
                          res.add(t);
                      }
          return new ArrayList<>(res);
      }'''),
    A('Fix one, hash set for the third', 'For each i, walk j > i and look up −(nums[i] + nums[j]) in a set of values seen between i and j. Sort first and store sorted triplets in a set to drop duplicates.', 'O(n²)', 'O(n)', '''
      sort(nums); res = set
      for i in 0..n-1:
        seen = empty set
        for j in i+1..n-1:
          need = -(nums[i] + nums[j])
          if need in seen: res.add([nums[i], need, nums[j]])
          seen.add(nums[j])
      return list(res)''', '''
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
      }''', source='added'),
    A('Sort + fixed pointer + two pointers', 'Sort. For each i (skip if nums[i] == nums[i−1]), set lo = i+1, hi = n−1 and move them by comparing the sum to 0. On a match, record it, then skip duplicates on both sides.', 'O(n²)', 'O(1) extra (sort aside)', '''
      sort(nums)
      for i in 0..n-3:
        if i > 0 and nums[i] == nums[i-1]: continue
        lo = i+1, hi = n-1
        while lo < hi:
          sum = nums[i] + nums[lo] + nums[hi]
          if sum == 0:
            add [nums[i], nums[lo], nums[hi]]
            skip equal nums[lo], skip equal nums[hi]; lo++, hi--
          else if sum > 0: hi--
          else: lo++''', '''
      public List<List<Integer>> threeSum(int[] nums) {
          Arrays.sort(nums);
          List<List<Integer>> res = new ArrayList<>();
          int n = nums.length;
          for (int i = 0; i < n - 2; i++) {
              if (i > 0 && nums[i] == nums[i - 1]) continue;
              int lo = i + 1, hi = n - 1;
              while (lo < hi) {
                  int sum = nums[i] + nums[lo] + nums[hi];
                  if (sum == 0) {
                      res.add(Arrays.asList(nums[i], nums[lo], nums[hi]));
                      while (lo < hi && nums[lo] == nums[lo + 1]) lo++;
                      while (lo < hi && nums[hi] == nums[hi - 1]) hi--;
                      lo++;
                      hi--;
                  } else if (sum > 0) hi--;
                  else lo++;
              }
          }
          return res;
      }''', optimal=True),
  ],
  ['Skip duplicates for the fixed pointer (nums[i] == nums[i−1]) AND for lo/hi after a match.', 'Use else-if after a match; otherwise the same iteration also moves a pointer for sum > 0 or < 0.', 'Early exit: if nums[i] > 0 after sorting, no more triplets are possible.'])

P('container-with-most-water', ['two-pointers', 'greedy'],
  """You get an array height where height[i] is a vertical line at x = i. Pick two lines that, together with the x-axis, hold the most water, and return that maximum area. The container can't be tilted.""",
  [('height = [1,8,6,2,5,4,8,3,7]', '49', 'Lines at index 1 and 8: min(8,7) × 7.'), ('height = [1,1]', '1')],
  ['2 ≤ n ≤ 10⁵', '0 ≤ height[i] ≤ 10⁴'],
  ['Two pointers', 'Greedy'], 'Start with the widest pair. Area is limited by the shorter line, so moving the taller one can never help; always move the shorter line inward.',
  [
    A('Brute force', 'Try every pair of lines.', 'O(n²)', 'O(1)', '''
      best = 0
      for i < j: best = max(best, min(h[i], h[j]) * (j - i))
      return best''', '''
      public int maxArea(int[] height) {
          int best = 0;
          for (int i = 0; i < height.length; i++)
              for (int j = i + 1; j < height.length; j++)
                  best = Math.max(best, Math.min(height[i], height[j]) * (j - i));
          return best;
      }'''),
    A('Two pointers', 'low = 0, high = n−1. Record the area, then move whichever side is shorter.', 'O(n)', 'O(1)', '''
      l = 0, r = n - 1, best = 0
      while l < r:
        best = max(best, min(h[l], h[r]) * (r - l))
        if h[l] < h[r]: l++ else: r--
      return best''', '''
      public int maxArea(int[] height) {
          int l = 0, r = height.length - 1, best = 0;
          while (l < r) {
              best = Math.max(best, Math.min(height[l], height[r]) * (r - l));
              if (height[l] < height[r]) l++;
              else r--;
          }
          return best;
      }'''),
    A('Two pointers, skip shorter lines', 'Same, but after computing area with bottleneck h = min(h[l], h[r]), skip every line ≤ h on both sides, since none of them can beat the current container.', 'O(n)', 'O(1)', '''
      l = 0, r = n - 1, best = 0
      while l < r:
        h = min(height[l], height[r])
        best = max(best, h * (r - l))
        while l < r and height[l] <= h: l++
        while l < r and height[r] <= h: r--
      return best''', '''
      public int maxArea(int[] height) {
          int l = 0, r = height.length - 1, best = 0;
          while (l < r) {
              int h = Math.min(height[l], height[r]);
              best = Math.max(best, h * (r - l));
              while (l < r && height[l] <= h) l++;
              while (l < r && height[r] <= h) r--;
          }
          return best;
      }''', optimal=True),
  ],
  ['Width is r − l, not r − l + 1.', 'Moving the taller line can only shrink the width without raising the bottleneck, which is why the shorter one moves.'])

P('trapping-rain-water', ['two-pointers', 'prefix-sum'],
  """Given n non-negative bar heights (each bar 1 unit wide), compute how much rain water is trapped between the bars after it rains.""",
  [('height = [0,1,0,2,1,0,1,3,2,1,2,1]', '6'), ('height = [4,2,0,3,2,5]', '9')],
  ['1 ≤ n ≤ 2·10⁴', '0 ≤ height[i] ≤ 10⁵'],
  ['Two pointers', 'Prefix max'], 'Water above bar i = min(tallest bar on its left, tallest on its right) − height[i]. With two pointers, the side with the smaller max is already decided, so process that side.',
  [
    A('Brute force', 'For each bar, scan left and right for the tallest bars.', 'O(n²)', 'O(1)', '''
      res = 0
      for i in 1..n-2:
        lmax = max(h[0..i]); rmax = max(h[i..n-1])
        res += min(lmax, rmax) - h[i]''', '''
      public int trap(int[] height) {
          int n = height.length, res = 0;
          for (int i = 1; i < n - 1; i++) {
              int lmax = 0, rmax = 0;
              for (int j = 0; j <= i; j++) lmax = Math.max(lmax, height[j]);
              for (int j = i; j < n; j++) rmax = Math.max(rmax, height[j]);
              res += Math.min(lmax, rmax) - height[i];
          }
          return res;
      }''', source='added'),
    A('Prefix and suffix max arrays', 'Precompute maxPrefix[i] and maxSuffix[i], then sum min(maxPrefix[i], maxSuffix[i]) − height[i] for the inner bars.', 'O(n)', 'O(n)', '''
      maxL[i] = max(h[0..i]); maxR[i] = max(h[i..n-1])
      res = sum over i of min(maxL[i], maxR[i]) - h[i]''', '''
      public int trap(int[] height) {
          int n = height.length;
          int[] maxL = new int[n], maxR = new int[n];
          maxL[0] = height[0];
          for (int i = 1; i < n; i++) maxL[i] = Math.max(maxL[i - 1], height[i]);
          maxR[n - 1] = height[n - 1];
          for (int i = n - 2; i >= 0; i--) maxR[i] = Math.max(maxR[i + 1], height[i]);
          int res = 0;
          for (int i = 0; i < n; i++) res += Math.min(maxL[i], maxR[i]) - height[i];
          return res;
      }'''),
    A('Monotonic stack', 'Keep a decreasing stack of indices. A taller bar closes a "bowl": pop the bottom, and the water above it is (min(left wall, right wall) − bottom) × width between the walls.', 'O(n)', 'O(n)', '''
      stack = []; res = 0
      for i in 0..n-1:
        while stack and h[i] > h[stack.top]:
          bottom = pop()
          if stack empty: break
          left = stack.top
          res += (min(h[left], h[i]) - h[bottom]) * (i - left - 1)
        push(i)
      return res''', '''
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
      }''', source='added'),
    A('Two pointers', 'left = 1, right = n−2, with leftMax/rightMax from the ends. If leftMax ≤ rightMax, the left bar\'s water is decided by leftMax: update it, add leftMax − h[left], move left. Otherwise do the same on the right.', 'O(n)', 'O(1)', '''
      if n <= 2: return 0
      lmax = h[0], rmax = h[n-1], l = 1, r = n-2, res = 0
      while l <= r:
        if lmax <= rmax:
          lmax = max(lmax, h[l]); res += lmax - h[l]; l++
        else:
          rmax = max(rmax, h[r]); res += rmax - h[r]; r--
      return res''', '''
      public int trap(int[] height) {
          int n = height.length;
          if (n <= 2) return 0;
          int lmax = height[0], rmax = height[n - 1];
          int l = 1, r = n - 2, res = 0;
          while (l <= r) {
              if (lmax <= rmax) {
                  lmax = Math.max(lmax, height[l]);
                  res += lmax - height[l];
                  l++;
              } else {
                  rmax = Math.max(rmax, height[r]);
                  res += rmax - height[r];
                  r--;
              }
          }
          return res;
      }''', optimal=True),
  ],
  ['Update the max BEFORE adding water, so the amount never goes negative.', 'Loop while l <= r (not <) so the middle bar is counted.'])
