from lib import A, P

P('best-time-to-buy-and-sell-stock', ['sliding-window', 'greedy'],
  """prices[i] is a stock's price on day i. Choose one day to buy and a later day to sell to maximize profit. Return the maximum profit, or 0 if no profit is possible.""",
  [('prices = [7,1,5,3,6,4]', '5', 'Buy at 1, sell at 6.'), ('prices = [7,6,4,3,1]', '0')],
  ['1 ≤ prices.length ≤ 10⁵', '0 ≤ prices[i] ≤ 10⁴'],
  ['Sliding window', 'Greedy'], 'Selling on day i, the best buy is the cheapest price seen so far. Track that minimum and the best profit in one pass.',
  [
    A('Brute force', 'Try every buy day with every later sell day.', 'O(n²)', 'O(1)', '''
      best = 0
      for i < j: best = max(best, prices[j] - prices[i])
      return best''', '''
      public int maxProfit(int[] prices) {
          int best = 0;
          for (int i = 0; i < prices.length; i++)
              for (int j = i + 1; j < prices.length; j++)
                  best = Math.max(best, prices[j] - prices[i]);
          return best;
      }'''),
    A('Two pointers (buy, sell)', 'buy = 0, sell = 1. If prices[sell] ≥ prices[buy], record the profit and move sell; otherwise a cheaper day was found, so buy = sell.', 'O(n)', 'O(1)', '''
      buy = 0, sell = 1, best = 0
      while sell < n:
        if prices[sell] >= prices[buy]:
          best = max(best, prices[sell] - prices[buy])
        else: buy = sell
        sell++''', '''
      public int maxProfit(int[] prices) {
          int buy = 0, best = 0;
          for (int sell = 1; sell < prices.length; sell++) {
              if (prices[sell] >= prices[buy]) best = Math.max(best, prices[sell] - prices[buy]);
              else buy = sell;
          }
          return best;
      }'''),
    A('One pass, min so far', 'Keep minPriceYet. At each day, profit = price − minPriceYet; update the best profit, then the minimum.', 'O(n)', 'O(1)', '''
      minPrice = prices[0], best = 0
      for i in 1..n-1:
        best = max(best, prices[i] - minPrice)
        minPrice = min(minPrice, prices[i])
      return best''', '''
      public int maxProfit(int[] prices) {
          int minPrice = prices[0], best = 0;
          for (int i = 1; i < prices.length; i++) {
              best = Math.max(best, prices[i] - minPrice);
              minPrice = Math.min(minPrice, prices[i]);
          }
          return best;
      }''', optimal=True),
  ],
  ['Profit can never be negative: start best at 0.', 'You must buy before you sell, so a later low price cannot pair with an earlier high one.'])

P('longest-substring-without-repeating-characters', ['sliding-window', 'hashing', 'string'],
  """Given a string s, return the length of the longest substring (contiguous) that has no repeated characters.""",
  [('s = "abcabcbb"', '3', '"abc"'), ('s = "bbbbb"', '1'), ('s = "pwwkew"', '3', '"wke"; "pwke" is a subsequence, not a substring.')],
  ['0 ≤ s.length ≤ 5·10⁴', 'Letters, digits, symbols and spaces'],
  ['Sliding window'], "Grow the window to the right. When the new char was already seen inside the window, jump left to one past its last position, using a map of char → last index.",
  [
    A('Brute force', 'Check every substring for uniqueness with a set.', 'O(n³)', 'O(min(n, alphabet))', '''
      best = 0
      for i in 0..n-1:
        seen = set
        for j in i..n-1:
          if s[j] in seen: break
          seen.add(s[j]); best = max(best, j - i + 1)''', '''
      public int lengthOfLongestSubstring(String s) {
          int best = 0;
          for (int i = 0; i < s.length(); i++) {
              Set<Character> seen = new HashSet<>();
              for (int j = i; j < s.length(); j++) {
                  if (!seen.add(s.charAt(j))) break;
                  best = Math.max(best, j - i + 1);
              }
          }
          return best;
      }'''),
    A('Sliding window with a set', 'Window [l, r] holds unique chars. On a repeat, remove s[l] and move l forward one step at a time until the repeat is gone.', 'O(n)', 'O(min(n, alphabet))', '''
      seen = set, l = 0, best = 0
      for r in 0..n-1:
        while s[r] in seen: seen.remove(s[l]); l++
        seen.add(s[r])
        best = max(best, r - l + 1)''', '''
      public int lengthOfLongestSubstring(String s) {
          Set<Character> seen = new HashSet<>();
          int l = 0, best = 0;
          for (int r = 0; r < s.length(); r++) {
              while (seen.contains(s.charAt(r))) seen.remove(s.charAt(l++));
              seen.add(s.charAt(r));
              best = Math.max(best, r - l + 1);
          }
          return best;
      }''', source='added'),
    A('Sliding window with last-index map', "Store each char's last index. If the current char was seen at index ≥ left, jump left to that index + 1 instead of shrinking step by step.", 'O(n)', 'O(min(n, alphabet))', '''
      last = map char -> index, left = 0, best = 0
      for right in 0..n-1:
        c = s[right]
        if c in last and last[c] >= left: left = last[c] + 1
        last[c] = right
        best = max(best, right - left + 1)''', '''
      public int lengthOfLongestSubstring(String s) {
          Map<Character, Integer> last = new HashMap<>();
          int left = 0, best = 0;
          for (int right = 0; right < s.length(); right++) {
              char c = s.charAt(right);
              if (last.containsKey(c) && last.get(c) >= left) left = last.get(c) + 1;
              last.put(c, right);
              best = Math.max(best, right - left + 1);
          }
          return best;
      }''', optimal=True),
  ],
  ['The last[c] >= left check matters: an old occurrence outside the window must not move left backwards (e.g. "abba").', 'Substring means contiguous; don\'t confuse with subsequence.'])

P('longest-repeating-character-replacement', ['sliding-window', 'string'],
  """Given an uppercase string s and an integer k, you may change at most k characters to any other uppercase letter. Return the length of the longest substring that can be made of one repeated letter.""",
  [('s = "ABAB", k = 2', '4', 'Change both As (or both Bs).'), ('s = "AABABBA", k = 1', '4', '"AABA" → "AAAA".')],
  ['1 ≤ s.length ≤ 10⁵', 'Uppercase English letters', '0 ≤ k ≤ s.length'],
  ['Sliding window'], 'A window is valid when (window size − count of its most frequent letter) ≤ k. Only a bigger maxFreq can produce a longer answer, so the window never needs to shrink: slide it by one when invalid.',
  [
    A('Brute force', 'For every substring, count letters and check size − maxCount ≤ k.', 'O(26 · n²)', 'O(26)', '''
      best = 0
      for i in 0..n-1:
        count = int[26]; maxF = 0
        for j in i..n-1:
          maxF = max(maxF, ++count[s[j]-'A'])
          if (j - i + 1) - maxF <= k: best = max(best, j - i + 1)''', '''
      public int characterReplacement(String s, int k) {
          int best = 0;
          for (int i = 0; i < s.length(); i++) {
              int[] count = new int[26];
              int maxF = 0;
              for (int j = i; j < s.length(); j++) {
                  maxF = Math.max(maxF, ++count[s.charAt(j) - 'A']);
                  if (j - i + 1 - maxF <= k) best = Math.max(best, j - i + 1);
              }
          }
          return best;
      }''', source='added'),
    A('Sliding window (never shrinks)', 'Expand r and update maxFreq. If window − maxFreq > k, drop s[l] and move l by one, so the window shifts right instead of shrinking. maxFreq is never decreased; a longer valid window needs a larger maxFreq anyway.', 'O(n)', 'O(26)', '''
      count = int[26], l = 0, maxF = 0, res = 0
      for r in 0..n-1:
        maxF = max(maxF, ++count[s[r]-'A'])
        if (r - l + 1) - maxF > k:
          count[s[l]-'A']--; l++
        res = max(res, r - l + 1)''', '''
      public int characterReplacement(String s, int k) {
          int[] count = new int[26];
          int l = 0, maxF = 0, res = 0;
          for (int r = 0; r < s.length(); r++) {
              maxF = Math.max(maxF, ++count[s.charAt(r) - 'A']);
              if ((r - l + 1) - maxF > k) {
                  count[s.charAt(l) - 'A']--;
                  l++;
              }
              res = Math.max(res, r - l + 1);
          }
          return res;
      }''', optimal=True),
  ],
  ['Not recomputing maxFreq after shrinking looks wrong but is fine: the answer only grows when maxFreq grows.', 'Use if, not while: the window moves by exactly one, keeping its best size.'])

P('permutation-in-string', ['sliding-window', 'hashing', 'string'],
  """Given strings s1 and s2, return true if some permutation of s1 appears as a contiguous substring of s2.""",
  [('s1 = "ab", s2 = "eidbaooo"', 'true', '"ba" is in s2.'), ('s1 = "ab", s2 = "eidboaoo"', 'false')],
  ['1 ≤ s1.length, s2.length ≤ 10⁴', 'Lowercase English letters'],
  ['Sliding window', 'Counting'], 'A permutation has the same letter counts. Slide a window of length |s1| over s2 and compare counts, or keep one count map and never let any count go negative.',
  [
    A('Brute force', 'For every window of length |s1| in s2, count its letters and compare with s1\'s counts.', 'O(n · m), m = |s1|', 'O(26)', '''
      need = counts of s1
      for i in 0..len(s2)-len(s1):
        if counts of s2[i .. i+len(s1)) == need: return true
      return false''', '''
      public boolean checkInclusion(String s1, String s2) {
          int m = s1.length();
          int[] need = new int[26];
          for (char c : s1.toCharArray()) need[c - 'a']++;
          for (int i = 0; i + m <= s2.length(); i++) {
              int[] have = new int[26];
              for (int j = i; j < i + m; j++) have[s2.charAt(j) - 'a']++;
              if (Arrays.equals(need, have)) return true;
          }
          return false;
      }'''),
    A('Two count arrays + matches', 'Keep counts for s1 and for the current window, plus matches = how many of the 26 letters have equal counts. When sliding, update matches before and after changing each count; matches == 26 means found.', 'O(n)', 'O(26)', '''
      fill s1Map and s2Map with the first window
      matches = number of i where s1Map[i] == s2Map[i]
      for each slide (remove s2[low], add s2[high+1]):
        if matches == 26: return true
        for the removed and the added letter:
          if equal before change: matches--
          change count
          if equal after change: matches++
      return matches == 26''', '''
      public boolean checkInclusion(String s1, String s2) {
          int m = s1.length(), n = s2.length();
          if (m > n) return false;
          int[] a = new int[26], b = new int[26];
          for (int i = 0; i < m; i++) {
              a[s1.charAt(i) - 'a']++;
              b[s2.charAt(i) - 'a']++;
          }
          int matches = 0;
          for (int i = 0; i < 26; i++) if (a[i] == b[i]) matches++;
          for (int r = m; r < n; r++) {
              if (matches == 26) return true;
              int in = s2.charAt(r) - 'a', out = s2.charAt(r - m) - 'a';
              if (a[in] == b[in]) matches--;
              b[in]++;
              if (a[in] == b[in]) matches++;
              if (a[out] == b[out]) matches--;
              b[out]--;
              if (a[out] == b[out]) matches++;
          }
          return matches == 26;
      }'''),
    A('One count array with a guard', "Load s1's counts. For each right char, decrement its count; while it's negative, give back s2[left] and move left. If the window length equals |s1|, it's a permutation.", 'O(n)', 'O(26)', '''
      count = counts of s1, left = 0
      for right in 0..len(s2)-1:
        count[s2[right]]--
        while count[s2[right]] < 0:
          count[s2[left]]++; left++
        if right - left + 1 == len(s1): return true
      return false''', '''
      public boolean checkInclusion(String s1, String s2) {
          int[] count = new int[26];
          for (char c : s1.toCharArray()) count[c - 'a']++;
          int left = 0;
          for (int right = 0; right < s2.length(); right++) {
              int c = s2.charAt(right) - 'a';
              count[c]--;
              while (count[c] < 0) count[s2.charAt(left++) - 'a']++;
              if (right - left + 1 == s1.length()) return true;
          }
          return false;
      }''', optimal=True),
  ],
  ['Why the guard works: no count is ever negative, so a window of exactly |s1| chars must have used each s1 letter exactly as often as needed.', 'Return false early when s1 is longer than s2.'])

P('minimum-window-substring', ['sliding-window', 'hashing', 'string'],
  """Given strings s and t, return the shortest substring of s that contains every character of t (including duplicates). Return "" if none exists. The answer is unique.""",
  [('s = "ADOBECODEBANC", t = "ABC"', '"BANC"'), ('s = "a", t = "aa"', '""', 'Need two a\'s.')],
  ['1 ≤ s.length, t.length ≤ 10⁵', 'Upper- and lowercase English letters'],
  ['Sliding window'], 'Expand right until the window has everything (have == need), then shrink from the left while it stays valid, recording the smallest window.',
  [
    A('Brute force', 'Check every substring of s against t\'s counts.', 'O(n² · 52)', 'O(52)', '''
      best = ""
      for i in 0..n-1:
        window counts = empty
        for j in i..n-1:
          add s[j]; if window covers t and shorter than best: best = s[i..j]
      return best''', '''
      public String minWindow(String s, String t) {
          int[] need = new int[128];
          for (char c : t.toCharArray()) need[c]++;
          String best = "";
          for (int i = 0; i < s.length(); i++) {
              int[] have = new int[128];
              for (int j = i; j < s.length(); j++) {
                  have[s.charAt(j)]++;
                  if ((best.isEmpty() || j - i + 1 < best.length()) && covers(have, need)) {
                      best = s.substring(i, j + 1);
                      break;
                  }
              }
          }
          return best;
      }

      private boolean covers(int[] have, int[] need) {
          for (int c = 0; c < 128; c++) if (have[c] < need[c]) return false;
          return true;
      }''', source='added'),
    A('Sliding window with have / need', 'tMap holds t\'s counts; need = number of distinct chars in t. Grow right: when a char\'s window count reaches its tMap count, have++. While have == need, record the window, then remove s[left]; if it drops below tMap, have−−; left++.', 'O(n + m)', 'O(128)', '''
      tMap = counts of t; need = distinct chars in t
      have = 0, left = 0, minLen = inf, minLeft = 0
      for right in 0..n-1:
        c = s[right]; window[c]++
        if tMap[c] > 0 and window[c] == tMap[c]: have++
        while have == need:
          if right - left + 1 < minLen: minLen = right-left+1; minLeft = left
          d = s[left]; window[d]--
          if tMap[d] > 0 and window[d] < tMap[d]: have--
          left++
      return minLen == inf ? "" : s[minLeft .. minLeft+minLen)''', '''
      public String minWindow(String s, String t) {
          if (s.length() < t.length()) return "";
          int[] tMap = new int[128], window = new int[128];
          int need = 0;
          for (char c : t.toCharArray()) if (tMap[c]++ == 0) need++;
          int have = 0, left = 0, minLen = Integer.MAX_VALUE, minLeft = 0;
          for (int right = 0; right < s.length(); right++) {
              char c = s.charAt(right);
              window[c]++;
              if (tMap[c] > 0 && window[c] == tMap[c]) have++;
              while (have == need) {
                  if (right - left + 1 < minLen) {
                      minLen = right - left + 1;
                      minLeft = left;
                  }
                  char d = s.charAt(left++);
                  window[d]--;
                  if (tMap[d] > 0 && window[d] < tMap[d]) have--;
              }
          }
          return minLen == Integer.MAX_VALUE ? "" : s.substring(minLeft, minLeft + minLen);
      }''', optimal=True),
  ],
  ['Count have on distinct characters, not total characters; increment only when the count becomes exactly equal.', 'Use a 128-size array: the strings mix upper- and lowercase.'])

P('sliding-window-maximum', ['sliding-window', 'monotonic-queue', 'heap'],
  """Given an array nums and a window size k that slides from left to right one step at a time, return the maximum of each window.""",
  [('nums = [1,3,-1,-3,5,3,6,7], k = 3', '[3,3,5,5,6,7]'), ('nums = [1], k = 1', '[1]')],
  ['1 ≤ nums.length ≤ 10⁵', '1 ≤ k ≤ nums.length'],
  ['Monotonic deque'], "Keep a deque of indices whose values are decreasing. A new value evicts every smaller value from the back (they can never be a max again); the front is the current max; drop the front when it leaves the window.",
  [
    A('Brute force', 'Scan each window for its maximum.', 'O(n · k)', 'O(1)', '''
      for i in 0..n-k:
        res[i] = max(nums[i .. i+k))''', '''
      public int[] maxSlidingWindow(int[] nums, int k) {
          int n = nums.length;
          int[] res = new int[n - k + 1];
          for (int i = 0; i + k <= n; i++) {
              int m = Integer.MIN_VALUE;
              for (int j = i; j < i + k; j++) m = Math.max(m, nums[j]);
              res[i] = m;
          }
          return res;
      }''', source='added'),
    A('Max-heap', 'Push (value, index) into a max-heap; before reading the top, pop entries whose index left the window.', 'O(n log n)', 'O(n)', '''
      heap = max-heap of (value, index)
      for i in 0..n-1:
        push (nums[i], i)
        if i >= k-1:
          while top.index <= i - k: pop
          res[i-k+1] = top.value''', '''
      public int[] maxSlidingWindow(int[] nums, int k) {
          int n = nums.length;
          int[] res = new int[n - k + 1];
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> b[0] - a[0]);
          for (int i = 0; i < n; i++) {
              heap.add(new int[]{nums[i], i});
              if (i >= k - 1) {
                  while (heap.peek()[1] <= i - k) heap.poll();
                  res[i - k + 1] = heap.peek()[0];
              }
          }
          return res;
      }''', source='added'),
    A('Monotonic deque', 'Deque holds indices with decreasing values. For each i: pop from the back while nums[i] > nums[back]; push i; pop the front if its index ≤ i − k; once i ≥ k−1 the front is the answer.', 'O(n)', 'O(k)', '''
      dq = deque of indices
      for i in 0..n-1:
        while dq and nums[i] > nums[dq.back]: dq.popBack()
        dq.pushBack(i)
        if dq.front <= i - k: dq.popFront()
        if i >= k - 1: res[i-k+1] = nums[dq.front]''', '''
      public int[] maxSlidingWindow(int[] nums, int k) {
          int n = nums.length;
          int[] res = new int[n - k + 1];
          Deque<Integer> dq = new ArrayDeque<>();
          for (int i = 0; i < n; i++) {
              while (!dq.isEmpty() && nums[i] > nums[dq.peekLast()]) dq.pollLast();
              dq.offerLast(i);
              if (dq.peekFirst() <= i - k) dq.pollFirst();
              if (i >= k - 1) res[i - k + 1] = nums[dq.peekFirst()];
          }
          return res;
      }''', optimal=True),
  ],
  ['Store indices, not values, so you can tell when the front has left the window.', 'Each index is pushed and popped at most once, which is why it is O(n) despite the inner while.'])
