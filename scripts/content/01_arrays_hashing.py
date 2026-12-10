from lib import A, P

P('contains-duplicate', ['hashing', 'sorting'],
  """Given an integer array nums, return true if any value appears at least twice, and false if every element is distinct.""",
  [('nums = [1,2,3,1]', 'true', '1 appears twice.'), ('nums = [1,2,3,4]', 'false')],
  ['1 ≤ nums.length ≤ 10⁵', '-10⁹ ≤ nums[i] ≤ 10⁹'],
  ['Hashing'], "A set remembers what you've seen; the first value already in it is a duplicate.",
  [
    A('Brute force', 'Compare every pair with nested loops.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        for j in i+1..n-1:
          if nums[i] == nums[j]: return true
      return false''', '''
      public boolean containsDuplicate(int[] nums) {
          for (int i = 0; i < nums.length; i++)
              for (int j = i + 1; j < nums.length; j++)
                  if (nums[i] == nums[j]) return true;
          return false;
      }'''),
    A('Sorting', 'Sort, then duplicates sit next to each other: check nums[i] == nums[i-1].', 'O(n log n)', 'O(log n) sort stack', '''
      sort(nums)
      for i in 1..n-1:
        if nums[i] == nums[i-1]: return true
      return false''', '''
      public boolean containsDuplicate(int[] nums) {
          Arrays.sort(nums);
          for (int i = 1; i < nums.length; i++)
              if (nums[i] == nums[i - 1]) return true;
          return false;
      }'''),
    A('HashSet', "Walk the array; if the value is already in the set it's a duplicate, otherwise add it.", 'O(n)', 'O(n)', '''
      seen = empty set
      for x in nums:
        if x in seen: return true
        seen.add(x)
      return false''', '''
      public boolean containsDuplicate(int[] nums) {
          Set<Integer> set = new HashSet<>();
          for (int x : nums) {
              if (set.contains(x)) return true;
              set.add(x);
          }
          return false;
      }''', optimal=True),
  ],
  ['Sorting changes the input array; say so if the interviewer cares.', 'set.add(x) returns false when x is already present, so the check and insert can be one call.'])

P('valid-anagram', ['hashing', 'sorting', 'string'],
  """Given two strings s and t, return true if t is an anagram of s: both use exactly the same letters, the same number of times, in any order.""",
  [('s = "anagram", t = "nagaram"', 'true'), ('s = "rat", t = "car"', 'false')],
  ['1 ≤ s.length, t.length ≤ 5·10⁴', 's and t are lowercase English letters'],
  ['Hashing', 'Counting'], 'Anagrams have identical letter counts; count up for s, count down for t, and every count must end at zero.',
  [
    A('Sorting', 'Sort both strings; anagrams become identical.', 'O(n log n)', 'O(n)', '''
      if len(s) != len(t): return false
      return sorted(s) == sorted(t)''', '''
      public boolean isAnagram(String s, String t) {
          if (s.length() != t.length()) return false;
          char[] a = s.toCharArray(), b = t.toCharArray();
          Arrays.sort(a);
          Arrays.sort(b);
          return Arrays.equals(a, b);
      }'''),
    A('HashMap of counts', "Count each char of s in a map, then decrement for each char of t; a missing or zero count means it's not an anagram.", 'O(n)', 'O(k) distinct chars', '''
      if len(s) != len(t): return false
      count = map of char -> frequency in s
      for c in t:
        if count[c] is missing or 0: return false
        count[c] -= 1
      return true''', '''
      public boolean isAnagram(String s, String t) {
          if (s.length() != t.length()) return false;
          Map<Character, Integer> map = new HashMap<>();
          for (char c : s.toCharArray()) map.put(c, map.getOrDefault(c, 0) + 1);
          for (char c : t.toCharArray()) {
              if (map.getOrDefault(c, 0) == 0) return false;
              map.put(c, map.get(c) - 1);
          }
          return true;
      }'''),
    A('Frequency array', 'Lowercase letters only, so a 26-slot array replaces the map: ++ for s, -- for t, then all slots must be 0.', 'O(n)', 'O(1)', '''
      if len(s) != len(t): return false
      count = int[26]
      for i in 0..n-1:
        count[s[i]-'a']++
        count[t[i]-'a']--
      return all counts == 0''', '''
      public boolean isAnagram(String s, String t) {
          if (s.length() != t.length()) return false;
          int[] count = new int[26];
          for (int i = 0; i < s.length(); i++) {
              count[s.charAt(i) - 'a']++;
              count[t.charAt(i) - 'a']--;
          }
          for (int c : count) if (c != 0) return false;
          return true;
      }''', optimal=True),
  ],
  ['Check lengths first; otherwise s = "abc", t = "ab" slips through: every letter of t is found in s.', 'The 26-slot array only works for lowercase English letters. For Unicode, use the HashMap.'])

P('two-sum', ['hashing'],
  """Given an integer array nums and a target, return the indices of the two numbers that add up to target. Exactly one answer exists, and you can't use the same element twice. Return the indices in any order.""",
  [('nums = [2,7,11,15], target = 9', '[0,1]', 'nums[0] + nums[1] = 9'), ('nums = [3,2,4], target = 6', '[1,2]')],
  ['2 ≤ nums.length ≤ 10⁴', 'Exactly one valid answer'],
  ['Hashing'], 'For each number, the partner you need is target − x. Store what you need (or what you have) in a map and look it up in O(1).',
  [
    A('Brute force', 'Try every pair.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        for j in i+1..n-1:
          if nums[i] + nums[j] == target: return [i, j]''', '''
      public int[] twoSum(int[] nums, int target) {
          for (int i = 0; i < nums.length; i++)
              for (int j = i + 1; j < nums.length; j++)
                  if (nums[i] + nums[j] == target) return new int[]{i, j};
          return new int[0];
      }'''),
    A('Sort indices + two pointers', 'Sort the indices by value (so original positions survive), then move two pointers inward like Two Sum II.', 'O(n log n)', 'O(n)', '''
      idx = indices 0..n-1 sorted by nums[idx]
      l = 0, r = n - 1
      while l < r:
        sum = nums[idx[l]] + nums[idx[r]]
        if sum == target: return [idx[l], idx[r]]
        if sum < target: l++ else: r--''', '''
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
      }''', source='added'),
    A('One-pass HashMap', 'Map each needed complement (target − nums[i]) to its index. When a later number is a key, the pair is found.', 'O(n)', 'O(n)', '''
      need = map  // complement -> index
      for i in 0..n-1:
        if nums[i] in need: return [need[nums[i]], i]
        need[target - nums[i]] = i''', '''
      public int[] twoSum(int[] nums, int target) {
          Map<Integer, Integer> need = new HashMap<>();
          for (int i = 0; i < nums.length; i++) {
              if (need.containsKey(nums[i])) return new int[]{need.get(nums[i]), i};
              need.put(target - nums[i], i);
          }
          return new int[0];
      }''', optimal=True),
  ],
  ["Check the map before inserting the current index, or a number can pair with itself (e.g. target 6, x = 3).", 'Sorting + two pointers loses the original indices; this version of the problem wants indices.'])

P('group-anagrams', ['hashing', 'sorting', 'string'],
  """Given an array of strings, group the anagrams together (words made of the same letters with the same counts). Return the groups in any order.""",
  [('strs = ["eat","tea","tan","ate","nat","bat"]', '[["bat"],["nat","tan"],["ate","eat","tea"]]')],
  ['1 ≤ strs.length ≤ 10⁴', '0 ≤ strs[i].length ≤ 100', 'Lowercase English letters'],
  ['Hashing'], 'Give every word a canonical key that is identical for anagrams, then bucket words by key in a HashMap<key, list>.',
  [
    A('Sorted string as key', 'Sort each word\'s letters; anagrams share the sorted form. Map sorted → list of originals, return the map values.', 'O(n · k log k)', 'O(n · k)', '''
      groups = map<string, list>
      for w in strs:
        key = sort(chars of w)
        groups[key].add(w)
      return groups.values()''', '''
      public List<List<String>> groupAnagrams(String[] strs) {
          Map<String, List<String>> map = new HashMap<>();
          for (String w : strs) {
              char[] c = w.toCharArray();
              Arrays.sort(c);
              map.computeIfAbsent(new String(c), x -> new ArrayList<>()).add(w);
          }
          return new ArrayList<>(map.values());
      }'''),
    A('Letter-count key', 'Build a 26-count array per word (as in Valid Anagram) and turn it into a string like "1#0#2#…" with # as delimiter. No sorting needed.', 'O(n · k)', 'O(n · k)', '''
      groups = map<string, list>
      for w in strs:
        count = int[26]; for c in w: count[c-'a']++
        key = join(count, "#")
        groups[key].add(w)
      return groups.values()''', '''
      public List<List<String>> groupAnagrams(String[] strs) {
          Map<String, List<String>> map = new HashMap<>();
          for (String w : strs) {
              int[] count = new int[26];
              for (char c : w.toCharArray()) count[c - 'a']++;
              StringBuilder key = new StringBuilder();
              for (int x : count) key.append(x).append('#');
              map.computeIfAbsent(key.toString(), k -> new ArrayList<>()).add(w);
          }
          return new ArrayList<>(map.values());
      }''', optimal=True),
  ],
  ['Without a delimiter, counts like [1,11] and [11,1] produce the same key "111".', 'k is the maximum word length; say what n and k are when stating complexity.'])

P('top-k-frequent-elements', ['hashing', 'heap', 'bucket-sort'],
  """Given an integer array nums and an integer k, return the k most frequent elements, in any order. The answer is guaranteed to be unique.""",
  [('nums = [1,1,1,2,2,3], k = 2', '[1,2]'), ('nums = [1], k = 1', '[1]')],
  ['1 ≤ nums.length ≤ 10⁵', 'k is in [1, number of distinct elements]', 'Follow-up: better than O(n log n)'],
  ['Hashing', 'Bucket sort'], "A frequency can't exceed n, so use frequency itself as an array index: bucket[f] holds the numbers seen f times, then read buckets from high to low.",
  [
    A('Sort by frequency', 'Count with a map, sort the entries by count descending, take the first k.', 'O(n log n)', 'O(n)', '''
      count = map num -> freq
      entries = sort count entries by freq desc
      return first k keys''', '''
      public int[] topKFrequent(int[] nums, int k) {
          Map<Integer, Integer> count = new HashMap<>();
          for (int x : nums) count.merge(x, 1, Integer::sum);
          List<Map.Entry<Integer, Integer>> list = new ArrayList<>(count.entrySet());
          list.sort((a, b) -> b.getValue() - a.getValue());
          int[] res = new int[k];
          for (int i = 0; i < k; i++) res[i] = list.get(i).getKey();
          return res;
      }'''),
    A('Min-heap of size k', 'Count with a map, push entries into a min-heap ordered by count; pop whenever it grows past k. The heap ends with the k most frequent.', 'O(n log k)', 'O(n)', '''
      count = map num -> freq
      heap = min-heap by freq
      for (num, f) in count:
        heap.push(num)
        if heap.size > k: heap.pop()
      return heap contents''', '''
      public int[] topKFrequent(int[] nums, int k) {
          Map<Integer, Integer> count = new HashMap<>();
          for (int x : nums) count.merge(x, 1, Integer::sum);
          PriorityQueue<Integer> heap = new PriorityQueue<>((a, b) -> count.get(a) - count.get(b));
          for (int num : count.keySet()) {
              heap.add(num);
              if (heap.size() > k) heap.poll();
          }
          int[] res = new int[k];
          for (int i = 0; i < k; i++) res[i] = heap.poll();
          return res;
      }'''),
    A('Quickselect', 'Count, then partition the distinct numbers by frequency (like quicksort) until the k most frequent sit at the end. One side is discarded each round.', 'O(n) average, O(n²) worst', 'O(n)', '''
      count = map num -> freq; u = distinct nums
      target = len(u) - k
      quickselect on u by count until pivot index == target
      return u[target ..]''', '''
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

      private void swap(int[] u, int i, int j) { int t = u[i]; u[i] = u[j]; u[j] = t; }''', source='added'),
    A('Bucket sort', 'Count with a map. Make n+1 buckets; put each number in bucket[its frequency]. Walk buckets from the right until k numbers are collected.', 'O(n)', 'O(n)', '''
      count = map num -> freq
      buckets = list of n+1 empty lists
      for (num, f) in count: buckets[f].add(num)
      res = []
      for f from n down to 1:
        for num in buckets[f]:
          res.add(num); if len(res) == k: return res''', '''
      public int[] topKFrequent(int[] nums, int k) {
          Map<Integer, Integer> count = new HashMap<>();
          for (int x : nums) count.merge(x, 1, Integer::sum);
          List<List<Integer>> buckets = new ArrayList<>();
          for (int i = 0; i <= nums.length; i++) buckets.add(new ArrayList<>());
          for (int num : count.keySet()) buckets.get(count.get(num)).add(num);
          int[] res = new int[k];
          int idx = 0;
          for (int f = nums.length; f > 0 && idx < k; f--)
              for (int num : buckets.get(f))
                  if (idx < k) res[idx++] = num;
          return res;
      }''', optimal=True),
  ],
  ['Bucket array needs size n + 1 because a frequency can equal n.', 'With the heap, keep a MIN-heap of size k (pop the least frequent), not a max-heap of everything.'])

P('encode-and-decode-strings', ['string', 'design'],
  """Design encode, which turns a list of strings into one string, and decode, which turns that string back into the original list. The strings may contain any character, including digits and '#'.""",
  [('["Hello","World"]', 'encode → "5#Hello5#World", decode → ["Hello","World"]')],
  ['0 ≤ strs.length < 100', '0 ≤ strs[i].length < 200', 'Any ASCII characters allowed'],
  ['String', 'Length prefix'], "Prefix each string with its length and a '#'. The decoder reads digits up to '#', then takes exactly that many characters, so content can never be mistaken for a separator.",
  [
    A('Fixed-width length header', 'Write every length as exactly 4 digits (e.g. "0005Hello"), so the decoder always reads 4 chars of length and then that many chars. Works because lengths are < 10000.', 'O(n)', 'O(n)', '''
      encode: for s in strs: out += pad4(len(s)) + s
      decode: i = 0
        while i < len(s):
          len = int(s[i..i+4)); res.add(s[i+4 .. i+4+len)); i += 4 + len''', '''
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
      }''', source='added'),
    A('Length + # prefix', "Encode as len + '#' + str for each string. Decode: read digits up to '#', parse the length, slice that many chars, repeat.", 'O(n)', 'O(n)', '''
      encode(strs):
        return join(len(s) + "#" + s for s in strs)
      decode(s):
        i = 0; res = []
        while i < len(s):
          j = index of '#' from i
          len = int(s[i..j))
          res.add(s[j+1 .. j+1+len)); i = j+1+len
        return res''', '''
      public String encode(List<String> strs) {
          StringBuilder sb = new StringBuilder();
          for (String s : strs) sb.append(s.length()).append('#').append(s);
          return sb.toString();
      }

      public List<String> decode(String s) {
          List<String> res = new ArrayList<>();
          int i = 0;
          while (i < s.length()) {
              int j = i;
              while (s.charAt(j) != '#') j++;
              int len = Integer.parseInt(s.substring(i, j));
              res.add(s.substring(j + 1, j + 1 + len));
              i = j + 1 + len;
          }
          return res;
      }''', optimal=True),
  ],
  ["A plain separator (e.g. join with ',') breaks when a string contains that character. The length prefix is what makes it safe.", "Lengths can have several digits, so read up to '#' instead of taking one character."])

P('product-of-array-except-self', ['prefix-sum'],
  """Given an integer array nums, return an array answer where answer[i] is the product of every element except nums[i]. Solve it in O(n) time without using division.""",
  [('nums = [1,2,3,4]', '[24,12,8,6]'), ('nums = [-1,1,0,-3,3]', '[0,0,9,0,0]')],
  ['2 ≤ nums.length ≤ 10⁵', 'Products fit in a 32-bit integer', 'No division; follow-up: O(1) extra space'],
  ['Prefix / suffix products'], 'answer[i] = (product of everything left of i) × (product of everything right of i). Build the left products in the output, then sweep from the right with a running product.',
  [
    A('Brute force', 'For each i, multiply every other element.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        res[i] = product of nums[j] for j != i''', '''
      public int[] productExceptSelf(int[] nums) {
          int n = nums.length;
          int[] res = new int[n];
          for (int i = 0; i < n; i++) {
              int p = 1;
              for (int j = 0; j < n; j++) if (j != i) p *= nums[j];
              res[i] = p;
          }
          return res;
      }'''),
    A('Prefix and suffix arrays', 'prefix[i] = product of nums before i, suffix[i] = product after i; answer = prefix[i] × suffix[i]. E.g. [1,2,3,4]: prefix [1,1,2,6], suffix [24,12,4,1].', 'O(n)', 'O(n)', '''
      prefix[0] = 1; for i in 1..n-1: prefix[i] = prefix[i-1] * nums[i-1]
      suffix[n-1] = 1; for i in n-2..0: suffix[i] = suffix[i+1] * nums[i+1]
      res[i] = prefix[i] * suffix[i]''', '''
      public int[] productExceptSelf(int[] nums) {
          int n = nums.length;
          int[] prefix = new int[n], suffix = new int[n], res = new int[n];
          prefix[0] = 1;
          for (int i = 1; i < n; i++) prefix[i] = prefix[i - 1] * nums[i - 1];
          suffix[n - 1] = 1;
          for (int i = n - 2; i >= 0; i--) suffix[i] = suffix[i + 1] * nums[i + 1];
          for (int i = 0; i < n; i++) res[i] = prefix[i] * suffix[i];
          return res;
      }'''),
    A('Prefix in output, suffix on the fly', 'Same idea, but write prefix products straight into res, then sweep right-to-left multiplying in a running suffix product. No extra arrays.', 'O(n)', 'O(1) extra', '''
      res = all 1s
      prod = 1
      for i in 1..n-1: prod *= nums[i-1]; res[i] *= prod
      prod = 1
      for i in n-2..0: prod *= nums[i+1]; res[i] *= prod
      return res''', '''
      public int[] productExceptSelf(int[] nums) {
          int n = nums.length;
          int[] res = new int[n];
          Arrays.fill(res, 1);
          int prod = 1;
          for (int i = 1; i < n; i++) {
              prod *= nums[i - 1];
              res[i] *= prod;
          }
          prod = 1;
          for (int i = n - 2; i >= 0; i--) {
              prod *= nums[i + 1];
              res[i] *= prod;
          }
          return res;
      }''', optimal=True),
  ],
  ['Division fails with zeros (and is not allowed anyway).', 'The output array does not count as extra space, which is why the last approach is O(1).'])

P('valid-sudoku', ['hashing', 'matrix'],
  """Given a 9×9 Sudoku board (digits '1'–'9' or '.' for empty), return true if the filled cells are valid: no digit repeats in any row, any column, or any of the nine 3×3 boxes. The board doesn't have to be solvable.""",
  [('A partially filled board with no repeats', 'true'), ('Same board but two 8s in the top-left box', 'false')],
  ['board is 9×9', "Cells are '1'-'9' or '.'"],
  ['Hashing', 'Matrix'], 'One pass is enough if each cell checks three sets at once: its row, its column, and its box at index (r/3)*3 + c/3.',
  [
    A('Sets for rows, columns and boxes', 'Keep 9 row sets, 9 column sets and 9 box sets. For every filled cell, if its digit is already in any of its three sets, the board is invalid.', 'O(81) = O(1)', 'O(81) = O(1)', '''
      rows, cols, boxes = 9 sets each
      for r in 0..8, c in 0..8:
        d = board[r][c]; if d == '.': continue
        b = (r/3)*3 + c/3
        if d in rows[r] or cols[c] or boxes[b]: return false
        add d to rows[r], cols[c], boxes[b]
      return true''', '''
      public boolean isValidSudoku(char[][] board) {
          List<Set<Character>> rows = new ArrayList<>(), cols = new ArrayList<>(), boxes = new ArrayList<>();
          for (int i = 0; i < 9; i++) {
              rows.add(new HashSet<>());
              cols.add(new HashSet<>());
              boxes.add(new HashSet<>());
          }
          for (int r = 0; r < 9; r++) {
              for (int c = 0; c < 9; c++) {
                  char d = board[r][c];
                  if (d == '.') continue;
                  int b = (r / 3) * 3 + c / 3;
                  if (!rows.get(r).add(d) || !cols.get(c).add(d) || !boxes.get(b).add(d)) return false;
              }
          }
          return true;
      }''', optimal=True),
    A('Bit masks', 'Same single pass, but each row/column/box is a 9-bit int; bit d is set when digit d has been seen.', 'O(1)', 'O(1)', '''
      rows, cols, boxes = int[9] each
      for each filled cell (r, c) with digit d:
        bit = 1 << d; b = (r/3)*3 + c/3
        if rows[r] & bit or cols[c] & bit or boxes[b] & bit: return false
        rows[r] |= bit; cols[c] |= bit; boxes[b] |= bit
      return true''', '''
      public boolean isValidSudoku(char[][] board) {
          int[] rows = new int[9], cols = new int[9], boxes = new int[9];
          for (int r = 0; r < 9; r++) {
              for (int c = 0; c < 9; c++) {
                  if (board[r][c] == '.') continue;
                  int bit = 1 << (board[r][c] - '1');
                  int b = (r / 3) * 3 + c / 3;
                  if ((rows[r] & bit) != 0 || (cols[c] & bit) != 0 || (boxes[b] & bit) != 0) return false;
                  rows[r] |= bit;
                  cols[c] |= bit;
                  boxes[b] |= bit;
              }
          }
          return true;
      }''', source='added'),
  ],
  ['Box index is (r / 3) * 3 + c / 3. Mixing up r and c silently checks the wrong box.', 'Only validate filled cells; skip "."'])

P('longest-consecutive-sequence', ['hashing'],
  """Given an unsorted integer array nums, return the length of the longest run of consecutive integers (like 1,2,3,4) that can be formed from its values. Must run in O(n).""",
  [('nums = [100,4,200,1,3,2]', '4', 'The run is 1,2,3,4.'), ('nums = [0,3,7,2,5,8,4,6,0,1]', '9')],
  ['0 ≤ nums.length ≤ 10⁵', '-10⁹ ≤ nums[i] ≤ 10⁹'],
  ['Hashing'], "Put everything in a set. Only start counting from a number x whose x−1 is NOT in the set (a sequence start); then walk x+1, x+2… Each number is visited a constant number of times.",
  [
    A('Brute force', 'For every number, keep checking if x+1 exists by scanning the array.', 'O(n²) to O(n³)', 'O(1)', '''
      best = 0
      for x in nums:
        len = 1
        while (x + len) exists in nums (linear scan): len++
        best = max(best, len)''', '''
      public int longestConsecutive(int[] nums) {
          int best = 0;
          for (int x : nums) {
              int len = 1;
              while (contains(nums, x + len)) len++;
              best = Math.max(best, len);
          }
          return best;
      }

      private boolean contains(int[] nums, int v) {
          for (int x : nums) if (x == v) return true;
          return false;
      }'''),
    A('Sorting', 'Sort, then walk once: extend the run when next == prev + 1, skip duplicates, reset otherwise.', 'O(n log n)', 'O(log n) sort stack', '''
      if n == 0: return 0
      sort(nums); best = cur = 1
      for i in 1..n-1:
        if nums[i] == nums[i-1]: continue
        cur = (nums[i] == nums[i-1] + 1) ? cur + 1 : 1
        best = max(best, cur)''', '''
      public int longestConsecutive(int[] nums) {
          if (nums.length == 0) return 0;
          Arrays.sort(nums);
          int best = 1, cur = 1;
          for (int i = 1; i < nums.length; i++) {
              if (nums[i] == nums[i - 1]) continue;
              cur = nums[i] == nums[i - 1] + 1 ? cur + 1 : 1;
              best = Math.max(best, cur);
          }
          return best;
      }'''),
    A('HashSet, count from sequence starts', 'Add all to a set. For each x in the set, if x−1 is absent it starts a sequence: count upward while x+1 exists. Otherwise skip it.', 'O(n)', 'O(n)', '''
      set = all nums; best = 0
      for x in set:
        if x - 1 not in set:
          len = 1
          while x + len in set: len++
          best = max(best, len)
      return best''', '''
      public int longestConsecutive(int[] nums) {
          Set<Integer> set = new HashSet<>();
          for (int x : nums) set.add(x);
          int best = 0;
          for (int x : set) {
              if (!set.contains(x - 1)) {
                  int len = 1;
                  while (set.contains(x + len)) len++;
                  best = Math.max(best, len);
              }
          }
          return best;
      }''', optimal=True),
  ],
  ['Iterate over the set, not nums: with many duplicates, iterating nums repeats work.', 'Without the "x − 1 not in set" check the set approach degrades to O(n²).', 'Empty input returns 0.'])
