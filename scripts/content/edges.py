"""Edge cases to say out loud, per problem, applied by lib.P (content) and lib.T (tests).

EDGES[slug] = [E(name, io, why, *tests), ...]
  name  – plain words, short.
  io    – one line, `input → output`, LeetCode-style values (fits a 390 px phone: 45 chars at most).
  why   – one sentence: the concrete bug in the optimal approach's code this input catches.
  tests – (javaExpr, expected) pairs in the scripts/java/run_tests.py format (a third 'big' lets brute-force
          approaches time out on a huge input). They are appended to the slug's
          tests, so every io stays verified against every approach's Java. A case that can't be checked by
          running code (several valid answers the harness can't compare) passes unchecked='why' instead.
2–4 cases per problem; fewer only when a problem truly has fewer meaningful ones.
"""


def E(name, io, why, *tests, unchecked=None):
    assert len(io) <= 45, f'io too long ({len(io)}): {io}'
    assert tests or unchecked, f'{name}: give tests or say why it is unchecked'
    return {'name': name, 'io': io, 'why': why, 'tests': [list(t) for t in tests]}


EDGES = {}

# ── Arrays & Hashing ──────────────────────────────────────────────────────────
EDGES.update({
 'contains-duplicate': [
  E('One element', '[7] → false', 'Nothing to compare: the loop ends and the default return must be false.',
    ('new C().containsDuplicate(a(7))', 'false')),
  E('Duplicates far apart', '[1,2,3,1] → true', 'Comparing only neighbours misses it; the set (or sorting first) catches it.',
    ('new C().containsDuplicate(a(1,2,3,1))', 'true')),
 ],
 'valid-anagram': [
  E('Different lengths', 's="abc", t="ab" → false', 'Without the length check every letter of t is found in s and it returns true.',
    ('new C().isAnagram("abc","ab")', 'false')),
  E('Same letters, different counts', 's="aab", t="abb" → false', 'A set of letters says equal; only per-letter counts tell them apart.',
    ('new C().isAnagram("aab","abb")', 'false')),
 ],
 'two-sum': [
  E('Half the target, used once', '[3,2,4], t=6 → [1,2]', 'Insert before checking and 3 pairs with itself: [0,0].',
    ('new C().twoSum(a(3,2,4),6)', '~[1,2]')),
  E('Same value twice', '[3,3], t=6 → [0,1]', 'The first 3 must already be in the map when the second one arrives.',
    ('new C().twoSum(a(3,3),6)', '~[0,1]')),
 ],
 'group-anagrams': [
  E('Empty string', '[""] → [[""]]', 'All counts are zero, but the key is still built, so "" gets its own group.',
    ('new C().groupAnagrams(sa(""))', '~[[]]')),
  E('Same letters, different counts', '["ab","aab"] → [["ab"],["aab"]]', 'A key from the set of letters merges them; the key needs every count.',
    ('new C().groupAnagrams(sa("ab","aab"))', '~[[aab],[ab]]')),
  E('Counts that run together', '["abbbbbbbbbbb","aaaaaaaaaaab"] → 2 groups', 'Counts 1,11 and 11,1 both read "111…" without the # between counts.',
    ('new C().groupAnagrams(sa("abbbbbbbbbbb","aaaaaaaaaaab")).size()', '2')),
 ],
 'top-k-frequent-elements': [
  E('One value fills the array', '[5,5,5], k=1 → [5]', 'Frequency n lands in bucket n, so the bucket list needs n + 1 slots.',
    ('new C().topKFrequent(a(5,5,5),1)', '[5]')),
  E('k reaches the bottom bucket', '[1,1,2,3], k=3 → [1,2,3]', 'Collect down to bucket 1 (i > 0); stopping at i > 1 drops the singles.',
    ('new C().topKFrequent(a(1,1,2,3),3)', '~[1,2,3]')),
 ],
 'encode-and-decode-strings': [
  E('Empty list', '[] → "" → []', 'decode\'s loop never runs and must return an empty list, not [""].',
    ('new C().decode(new C().encode(ls()))', '[]')),
  E('Empty strings', '["",""] → "0#0#" → ["",""]', 'A length of 0 still adds an entry: substring(j+1, j+1) is "".',
    ('new C().decode(new C().encode(ls("","")))', '[,]')),
  E('# and digits inside a word', '["12#a","#"] → "4#12#a1##"', 'decode reads the length only up to the first #, then jumps len chars.',
    ('new C().decode(new C().encode(ls("12#a","#")))', '[12#a,#]')),
  E('Ten or more characters', '["abcdefghij"] → "10#abcdefghij"', 'The length has two digits; reading one character as the length breaks.',
    ('new C().decode(new C().encode(ls("abcdefghij")))', '[abcdefghij]')),
 ],
 'product-of-array-except-self': [
  E('Two elements', '[3,4] → [4,3]', 'Prefix and suffix start at 1, so each answer is just the other value.',
    ('new C().productExceptSelf(a(3,4))', '[4,3]')),
  E('One zero', '[1,2,0,4] → [0,0,8,0]', 'Total product ÷ nums[i] divides by zero; prefix × suffix just works.',
    ('new C().productExceptSelf(a(1,2,0,4))', '[0,0,8,0]')),
  E('Two zeros', '[0,2,0] → [0,0,0]', 'Every product includes a zero, even at the zeros themselves.',
    ('new C().productExceptSelf(a(0,2,0))', '[0,0,0]')),
 ],
 'valid-sudoku': [
  E('Empty board', 'all "." → true', 'Skip "." before adding to a set, or nine dots look like duplicates.',
    ('new C().isValidSudoku(cg(".........",".........",".........",".........",".........",".........",".........",".........","........."))', 'true')),
  E('Repeat only inside a box', '"5" at (0,0) and (1,1) → false', 'Rows and columns pass; only the box index (r/3)*3 + c/3 catches it.',
    ('new C().isValidSudoku(cg("5........",".5.......",".........",".........",".........",".........",".........",".........","........."))', 'false')),
  E('Repeat only in a column', '"9" at (0,4) and (8,4) → false', 'Columns are read as board[j][i]; swapping the indices there misses it.',
    ('new C().isValidSudoku(cg("....9....",".........",".........",".........",".........",".........",".........",".........","....9...."))', 'false')),
 ],
 'longest-consecutive-sequence': [
  E('Empty array', '[] → 0', 'The answer starts at 0; starting it at 1 returns 1 for no numbers.',
    ('new C().longestConsecutive(a())', '0')),
  E('Duplicates inside a run', '[1,2,2,3] → 3', 'The set drops the second 2; a sorted scan must skip equal neighbours, not reset.',
    ('new C().longestConsecutive(a(1,2,2,3))', '3')),
  E('Run crosses zero', '[0,-1,1] → 3', 'Only −1 starts a run (no −2 in the set); 0 and 1 are skipped as starts.',
    ('new C().longestConsecutive(a(0,-1,1))', '3')),
 ],
})

# ── Two Pointers ──────────────────────────────────────────────────────────────
EDGES.update({
 'valid-palindrome': [
  E('Only punctuation', '".," → true', 'The skip loops must stop at the bounds, or they run off the end of the string.',
    ('new C().isPalindrome(".,")', 'true')),
  E('Digits count', '"0P" → false', 'isLetterOrDigit keeps the 0; isLetter alone skips it and says true.',
    ('new C().isPalindrome("0P")', 'false')),
  E('Mixed case', '"Ab,a" → true', 'Lowercase both sides before comparing; "A" and "a" differ as chars.',
    ('new C().isPalindrome("Ab,a")', 'true')),
 ],
 'two-sum-ii-input-array-is-sorted': [
  E('Two elements', '[-1,0], t=-1 → [1,2]', 'The pointers start on the answer: check the sum before moving either one.',
    ('new C().twoSum(a(-1,0),-1)', '[1,2]')),
  E('Answer is two equal values', '[1,3,3,7], t=6 → [2,3]', 'The loop is first < last, so one 3 is never used twice.',
    ('new C().twoSum(a(1,3,3,7),6)', '[2,3]')),
 ],
 '3sum': [
  E('Exactly three numbers', '[-1,0,1] → [[-1,0,1]]', 'i runs only to n − 3, so low and high always have room.',
    ('new C().threeSum(a(-1,0,1))', '~[[-1,0,1]]')),
  E('All zeros', '[0,0,0,0] → [[0,0,0]]', 'i must skip equal values (nums[i] == nums[i−1]) or [0,0,0] is found again.',
    ('new C().threeSum(a(0,0,0,0))', '~[[0,0,0]]')),
  E('Repeats around a match', '[-2,0,0,2,2] → [[-2,0,2]]', 'After a match, move low past both 0s and high past both 2s, or it is added twice.',
    ('new C().threeSum(a(-2,0,0,2,2))', '~[[-2,0,2]]')),
 ],
 'container-with-most-water': [
  E('Two lines', '[1,1] → 1', 'Width is r − l (1), not r − l + 1.',
    ('new C().maxArea(a(1,1))', '1')),
 ],
 'trapping-rain-water': [
  E('One bar', '[5] → 0', 'No bar can hold water; with left = 1 and right = n − 2 the loop must not run.',
    ('new C().trap(a(5))', '0')),
  E('Rising bars', '[1,2,3,4] → 0', 'Update the max before adding water, or max − height goes negative.',
    ('new C().trap(a(1,2,3,4))', '0')),
  E('Single valley', '[3,0,3] → 3', 'left and right meet on the middle bar: loop while left <= right.',
    ('new C().trap(a(3,0,3))', '3')),
 ],
})

# ── Sliding Window ────────────────────────────────────────────────────────────
EDGES.update({
 'best-time-to-buy-and-sell-stock': [
  E('One day', '[5] → 0', 'The loop from i = 1 never runs; the answer stays at its start of 0.',
    ('new C().maxProfit(a(5))', '0')),
  E('Prices only fall', '[7,6,4,3,1] → 0', 'Every profit is negative; best must start at 0, not at the first profit.',
    ('new C().maxProfit(a(7,6,4,3,1))', '0')),
  E('Lowest price comes last', '[2,9,1,3] → 7', 'max − min would say 8, but you can\'t buy at 1 after selling at 9.',
    ('new C().maxProfit(a(2,9,1,3))', '7')),
 ],
 'longest-substring-without-repeating-characters': [
  E('Empty string', '"" → 0', 'The loop never runs; the answer starts at 0.',
    ('new C().lengthOfLongestSubstring("")', '0')),
  E('Repeat outside the window', '"abba" → 2', 'Without last[c] >= left, the second a moves left back to 1.',
    ('new C().lengthOfLongestSubstring("abba")', '2')),
  E('Spaces and symbols', '"a b!" → 4', 'Any character counts, so key the map by char, not a 26-letter array.',
    ('new C().lengthOfLongestSubstring("a b!")', '4')),
 ],
 'longest-repeating-character-replacement': [
  E('No replacements', '"AABA", k=0 → 2', 'With k = 0 the window shrinks at the first different letter.',
    ('new C().characterReplacement("AABA",0)', '2')),
  E('k bigger than needed', '"AB", k=2 → 2', 'Return the window length, not maxFreq + k (3), which runs past the string.',
    ('new C().characterReplacement("AB",2)', '2')),
 ],
 'permutation-in-string': [
  E('s1 longer than s2', 's1="abc", s2="ab" → false', 'No window of |s1| letters fits, so the size check is never true.',
    ('new C().checkInclusion("abc","ab")', 'false')),
  E('Right letters, wrong counts', 's1="aab", s2="abba" → false', '"abb" has the same letters but one a too few; compare counts.',
    ('new C().checkInclusion("aab","abba")', 'false')),
  E('Match at the very end', 's1="ab", s2="xxba" → true', 'A fixed window must be checked after adding s2\'s last letter too.',
    ('new C().checkInclusion("ab","xxba")', 'true')),
 ],
 'minimum-window-substring': [
  E('Not enough copies', 's="a", t="aa" → ""', 'minLen stays at MAX_VALUE; return "" instead of a substring.',
    ('new C().minWindow("a","aa")', '')),
  E('Repeated letter in t', 's="aab", t="aa" → "aa"', 'have goes up only when a\'s count reaches 2, not on the first a.',
    ('new C().minWindow("aab","aa")', 'aa')),
  E('Case matters', 's="aA", t="A" → "A"', '"a" and "A" are different: a 128-slot array keeps them apart.',
    ('new C().minWindow("aA","A")', 'A')),
 ],
 'sliding-window-maximum': [
  E('Window of one', '[4,2,12], k=1 → [4,2,12]', 'Each index leaves the front one step later: evict while front <= i − k.',
    ('new C().maxSlidingWindow(a(4,2,12),1)', '[4,2,12]')),
  E('Window is the whole array', '[1,3,2], k=3 → [3]', 'One window only: the result has n − k + 1 = 1 slot.',
    ('new C().maxSlidingWindow(a(1,3,2),3)', '[3]')),
  E('Falling values', '[9,8,7,6], k=2 → [9,8,7]', 'Nothing pops from the back, so the old max must leave by its index.',
    ('new C().maxSlidingWindow(a(9,8,7,6),2)', '[9,8,7]')),
 ],
})

# ── Stack ─────────────────────────────────────────────────────────────────────
EDGES.update({
 'valid-parentheses': [
  E('Only a closer', '")" → false', 'Check the stack is empty before peeking, or it throws.',
    ('new C().isValid(")")', 'false')),
  E('Only openers', '"((" → false', 'No mismatch is ever seen; the stack must be empty at the end.',
    ('new C().isValid("((")', 'false')),
  E('Crossed pairs', '"([)]" → false', 'Counting each type passes; only the stack top catches the order.',
    ('new C().isValid("([)]")', 'false')),
 ],
 'min-stack': [
  E('Same minimum twice', 'push 1, 1; pop → getMin 1', 'Push with <= so each copy of the min saves the one before it.',
    ('C s = new C(); s.push(1); s.push(1); s.pop(); return s.getMin();', '1')),
  E('Pop the minimum', 'push 2, 1; pop → getMin 2', 'Popping the min must bring back the min from before it was pushed.',
    ('C s = new C(); s.push(2); s.push(1); s.pop(); return s.getMin();', '2')),
 ],
 'evaluate-reverse-polish-notation': [
  E('Negative number', '["-3"] → -3', '"-3" is a number, not minus: compare the whole token, not its first char.',
    ('new C().evalRPN(sa("-3"))', '-3')),
  E('Operand order', '["2","4","-"] → -2', 'The first pop is the right operand: b − a, not a − b.',
    ('new C().evalRPN(sa("2","4","-"))', '-2')),
  E('Negative division', '["-7","2","/"] → -3', 'Truncate toward zero like Java\'s /; floor division gives −4.',
    ('new C().evalRPN(sa("-7","2","/"))', '-3')),
 ],
 'generate-parentheses': [
  E('Two pairs', 'n=2 → ["(())","()()"]', 'Add ")" only while close < open; close < n also makes ")(()".',
    ('new C().generateParenthesis(2)', '~[(()),()()]')),
 ],
 'daily-temperatures': [
  E('Same temperature', '[70,70,71] → [2,1,0]', 'Pop only for strictly warmer (<); an equal day is not warmer.',
    ('new C().dailyTemperatures(a(70,70,71))', '[2,1,0]')),
  E('Only cooling', '[80,70,60] → [0,0,0]', 'Every day stays on the stack; their answers keep the default 0.',
    ('new C().dailyTemperatures(a(80,70,60))', '[0,0,0]')),
 ],
 'car-fleet': [
  E('Catch up exactly at target', 't=10, pos=[0,5], sp=[2,1] → 1', 'Both take 5 hours: start a new fleet only on a strictly bigger time.',
    ('new C().carFleet(10,a(0,5),a(2,1))', '1')),
  E('Times differ by a fraction', 't=10, pos=[0,1], sp=[3,3] → 2', '3.33 h vs 3 h: integer division makes both 3 and merges them.',
    ('new C().carFleet(10,a(0,1),a(3,3))', '2')),
 ],
 'largest-rectangle-in-histogram': [
  E('Rising bars', '[1,2,3,4] → 6', 'Nothing pops in the loop; only the flush at the end finds the answer.',
    ('new C().largestRectangleArea(a(1,2,3,4))', '6')),
  E('All the same height', '[2,2,2] → 6', 'Width runs back to pse = −1: nse − pse − 1 = 3.',
    ('new C().largestRectangleArea(a(2,2,2))', '6')),
  E('Zero-height bar', '[2,0,2] → 2', 'The 0 splits the bars: no rectangle can stretch across it.',
    ('new C().largestRectangleArea(a(2,0,2))', '2')),
 ],
})

# ── Binary Search ─────────────────────────────────────────────────────────────
EDGES.update({
 'binary-search': [
  E('One element, target there', '[5], t=5 → 0', 'Loop must run when low == high; with low < high it never runs.',
    ('new C().search(a(5),5)', '0')),
  E('One element, target missing', '[5], t=3 → -1', 'Loop must stop: a wrong mid ± 1 spins forever.',
    ('new C().search(a(5),3)', '-1')),
  E('Target at either end', '[1,3,5], t=1 → 0 · t=5 → 2', 'Off-by-one in mid ± 1 shows up here first.',
    ('new C().search(a(1,3,5),1)', '0'), ('new C().search(a(1,3,5),5)', '2')),
  E('Target outside the array', '[1,3,5], t=0 or 9 → -1', 'low and high cross at the edge without indexing out of bounds.',
    ('new C().search(a(1,3,5),0)', '-1'), ('new C().search(a(1,3,5),9)', '-1')),
 ],
 'search-a-2d-matrix': [
  E('More columns than rows', '[[1,2,3],[4,5,6]], t=3 → true', 'row = mid / cols, col = mid % cols; using the row count reads the wrong cell.',
    ('new C().searchMatrix(new int[][]{{1,2,3},{4,5,6}},3)', 'true')),
  E('Smaller than everything', '[[1,3],[5,7]], t=0 → false', 'high drops to −1 and the loop ends before any index goes negative.',
    ('new C().searchMatrix(new int[][]{{1,3},{5,7}},0)', 'false')),
 ],
 'koko-eating-bananas': [
  E('One pile, one per hour', '[10], h=10 → 1', 'The search starts at speed 1, not 0, which would divide by zero.',
    ('new C().minEatingSpeed(a(10),10)', '1')),
  E('One hour per pile', '[3,6,7], h=3 → 7', 'The answer is the biggest pile, the top of the range: high must start there.',
    ('new C().minEatingSpeed(a(3,6,7),3)', '7')),
 ],
 'find-minimum-in-rotated-sorted-array': [
  E('Not rotated', '[11,13,15,17] → 11', 'The left half is always sorted, so the min comes from nums[low] = 11.',
    ('new C().findMin(a(11,13,15,17))', '11')),
  E('Two elements', '[2,1] → 1', 'low == mid: use nums[low] <= nums[mid], or it goes left and returns 2.',
    ('new C().findMin(a(2,1))', '1')),
 ],
 'search-in-rotated-sorted-array': [
  E('One element, target missing', '[1], t=0 → -1', 'The loop runs once (low == high) and then stops.',
    ('new C().search(a(1),0)', '-1')),
  E('Two elements', '[3,1], t=1 → 1', 'low == mid: nums[low] <= nums[mid] must count a one-element half as sorted.',
    ('new C().search(a(3,1),1)', '1')),
  E('Target at the sorted half\'s edge', '[4,5,6,7,0,1,2], t=4 → 0', 'The range check must include nums[low]; with < it searches the wrong half.',
    ('new C().search(a(4,5,6,7,0,1,2),4)', '0')),
 ],
 'time-based-key-value-store': [
  E('Before the first set', 'set(a,x,5); get(a,3) → ""', 'No time is ≤ 3: the floor search returns its starting "".',
    ('C t = new C(); t.set("a","x",5); return t.get("a",3);', '')),
  E('Unknown key', 'get(b,9) → ""', 'map.get gives null: return "" before searching.',
    ('C t = new C(); t.set("a","x",5); return t.get("b",9);', '')),
  E('Between two sets', 'set(a,x,1), set(a,y,4); get(a,3) → "x"', 'No exact match: remember the last time < 3 while moving right.',
    ('C t = new C(); t.set("a","x",1); t.set("a","y",4); return t.get("a",3);', 'x')),
 ],
 'median-of-two-sorted-arrays': [
  E('One array empty', '[], [1] → 1.0', 'i can only be 0, so both of a\'s sides are the ±infinity sentinels.',
    ('new C().findMedianSortedArrays(a(),a(1))', '1.0')),
  E('Even total', '[1,2], [3,4] → 2.5', 'Divide by 2.0; integer division gives 2.',
    ('new C().findMedianSortedArrays(a(1,2),a(3,4))', '2.5')),
  E('Longer array first', '[1,3,8,9], [2] → 3.0', 'Swap to search the shorter one, or j = half − i goes negative.',
    ('new C().findMedianSortedArrays(a(1,3,8,9),a(2))', '3.0')),
 ],
})

# ── Linked List ───────────────────────────────────────────────────────────────
EDGES.update({
 'reverse-linked-list': [
  E('Empty list', '[] → []', 'curr is null from the start; return prev (null), not head.',
    ('new C().reverseList(ll())', 'null')),
  E('Two nodes', '[1,2] → [2,1]', 'The old head must end with next = null, or 1 and 2 point at each other.',
    ('new C().reverseList(ll(1,2))', '[2,1]')),
 ],
 'merge-two-sorted-lists': [
  E('Both empty', '[], [] → []', 'The loop never runs; return dummy.next (null), not dummy.',
    ('new C().mergeTwoLists(ll(),ll())', 'null')),
  E('One empty', '[], [0] → [0]', 'The loop needs both lists; the other one must still be attached after it.',
    ('new C().mergeTwoLists(ll(),ll(0))', '[0]')),
 ],
 'reorder-list': [
  E('Two nodes', '[1,2] → [1,2]', 'The second half is empty, so the merge loop (second != null) never runs.',
    ('ListNode h = ll(1,2); new C().reorderList(h); return h;', '[1,2]')),
  E('Odd length', '[1,2,3] → [1,3,2]', 'The middle node ends the list: cut with slow.next = null, or 2 → 3 → 2 loops.',
    ('ListNode h = ll(1,2,3); new C().reorderList(h); return h;', '[1,3,2]')),
 ],
 'remove-nth-node-from-end-of-list': [
  E('Remove the head', '[1,2], n=2 → [2]', 'The dummy gives second a node to stop on before the head.',
    ('new C().removeNthFromEnd(ll(1,2),2)', '[2]')),
  E('Only node', '[1], n=1 → []', 'dummy.next becomes null; return that, not the old head.',
    ('new C().removeNthFromEnd(ll(1),1)', 'null')),
  E('Remove the tail', '[1,2,3], n=1 → [1,2]', 'A gap of n + 1 stops second one node before the one to delete.',
    ('new C().removeNthFromEnd(ll(1,2,3),1)', '[1,2]')),
 ],
 'copy-list-with-random-pointer': [
  E('Empty list', '[] → []', 'Return null before interweaving; head.next would throw.',
    ('new C().copyRandomList(null)', 'null')),
  E('Random points to itself', '[[1,0]] → [[1,0]]', 'The copy\'s random must be the copy (itr.random.next), not the original.',
    ('Node h = rl(new int[][]{{1,0}}); Node c = new C().copyRandomList(h); return (c != h && c.random == c ? "copy " : "orig ") + H.s(c);', 'copy [[1,0]]')),
  E('Equal values', '[[3,null],[3,0]] → [[3,null],[3,0]]', 'Copies are found by node, never by value, so equal values can\'t mix up.',
    ('new C().copyRandomList(rl(new int[][]{{3,-1},{3,0}}))', '[[3,null],[3,0]]')),
 ],
 'add-two-numbers': [
  E('Carry past the end', '[5], [5] → [0,1]', 'After both lists end, a leftover carry still needs its own node.',
    ('new C().addTwoNumbers(ll(5),ll(5))', '[0,1]')),
  E('Different lengths', '[9,9], [1] → [0,0,1]', 'The carry keeps flowing through the longer list\'s leftover digits.',
    ('new C().addTwoNumbers(ll(9,9),ll(1))', '[0,0,1]')),
 ],
 'linked-list-cycle': [
  E('Empty list', '[] → false', 'fast is null at once: check fast before fast.next.',
    ('new C().hasCycle(ll())', 'false')),
  E('Two nodes, no cycle', '[1,2] → false', 'Compare after moving: both start at head, so checking first says true.',
    ('new C().hasCycle(ll(1,2))', 'false')),
  E('Node points to itself', '[1], pos=0 → true', 'One node is enough for a cycle; fast.next is never null.',
    ('ListNode h = ll(1); h.next = h; return new C().hasCycle(h);', 'true')),
 ],
 'find-the-duplicate-number': [
  E('Smallest input', '[1,1] → 1', 'Both pointers start equal, so phase 1 needs do-while; a while never starts.',
    ('new C().findDuplicate(a(1,1))', '1')),
  E('Repeated many times', '[3,3,3,3,3] → 3', 'sum − n(n+1)/2 only works for one extra copy; the cycle start doesn\'t care.',
    ('new C().findDuplicate(a(3,3,3,3,3))', '3')),
 ],
 'lru-cache': [
  E('Capacity 1', 'cap 1: put 1, put 2 → get(1) = -1', 'The second put evicts the first: check the size before adding the node.',
    ('C c = new C(1); c.put(1,1); c.put(2,2); return List.of(c.get(1), c.get(2));', '[-1,2]')),
  E('Put an existing key', 'cap 2: put 1, 2, 1, 3 → get(2) = -1', 'Re-putting 1 updates it and makes it recent; it must not evict or add a node.',
    ('C c = new C(2); c.put(1,1); c.put(2,2); c.put(1,10); c.put(3,3); return List.of(c.get(1), c.get(2), c.get(3));', '[10,-1,3]')),
  E('get makes a key recent', 'cap 2: put 1, 2; get 1; put 3 → get(2) = -1', 'get counts as a use: move the node to the front, so 2 is evicted.',
    ('C c = new C(2); c.put(1,1); c.put(2,2); c.get(1); c.put(3,3); return List.of(c.get(1), c.get(2), c.get(3));', '[1,-1,3]')),
 ],
 'merge-k-sorted-lists': [
  E('No lists', '[] → []', 'The heap stays empty; return dummy.next (null).',
    ('new C().mergeKLists(new ListNode[]{})', 'null')),
  E('Only empty lists', '[[],[]] → []', 'Skip null heads when filling the heap, or poll() hands back null.',
    ('new C().mergeKLists(new ListNode[]{null,null})', 'null')),
 ],
 'reverse-nodes-in-k-group': [
  E('Short final group', '[1,2,3,4,5], k=3 → [3,2,1,4,5]', 'Count k nodes before reversing; 4 and 5 stay as they are.',
    ('new C().reverseKGroup(ll(1,2,3,4,5),3)', '[3,2,1,4,5]')),
  E('k = 1', '[1,2,3], k=1 → [1,2,3]', 'Each group of one reverses to itself; the links must come out unchanged.',
    ('new C().reverseKGroup(ll(1,2,3),1)', '[1,2,3]')),
  E('One group is the whole list', '[1,2], k=2 → [2,1]', 'groupNext is null, so the new tail must end the list.',
    ('new C().reverseKGroup(ll(1,2),2)', '[2,1]')),
 ],
})

# ── Trees ─────────────────────────────────────────────────────────────────────
EDGES.update({
 'invert-binary-tree': [
  E('Empty tree', '[] → []', 'The base case returns null before reading any child.',
    ('new C().invertTree(tr())', 'null')),
  E('Only a left child', '[1,2] → [1,null,2]', 'Keep both inverted subtrees before reassigning, or the left child is lost.',
    ('new C().invertTree(tr(1,2))', '[1,null,2]')),
 ],
 'maximum-depth-of-binary-tree': [
  E('Empty tree', '[] → 0', 'null counts as depth 0, so a single leaf is 1.',
    ('new C().maxDepth(tr())', '0')),
  E('One long branch', '[1,null,2,null,3] → 3', 'Take the max of both sides: a missing left child (0) must not end the count.',
    ('new C().maxDepth(tr(1,null,2,null,3))', '3')),
 ],
 'diameter-of-binary-tree': [
  E('One node', '[1] → 0', 'The diameter counts edges: l + r, not l + r + 1.',
    ('new C().diameterOfBinaryTree(tr(1))', '0')),
  E('Longest path skips the root', '[1,2,null,3,4,5,null,null,6] → 4', 'The best path turns at 2, so track the best at every node, not just the root.',
    ('new C().diameterOfBinaryTree(tr(1,2,null,3,4,5,null,null,6))', '4')),
 ],
 'balanced-binary-tree': [
  E('Balanced at the root only', '[1,2,2,3,null,null,3,4,null,null,4] → false', 'Both sides of the root have height 3, but each 2 is off by 2: check every node.',
    ('new C().isBalanced(tr(1,2,2,3,null,null,3,4,null,null,4))', 'false')),
  E('A chain of three', '[1,null,2,null,3] → false', 'Heights 0 and 2: a missing child has height 0; −1 only means unbalanced.',
    ('new C().isBalanced(tr(1,null,2,null,3))', 'false')),
 ],
 'same-tree': [
  E('Both empty', '[], [] → true', 'Two nulls are equal: the first check must return true.',
    ('new C().isSameTree(tr(),tr())', 'true')),
  E('One empty', '[1], [] → false', 'Check for null before reading .val.',
    ('new C().isSameTree(tr(1),tr())', 'false')),
  E('Same values, different shape', '[1,2], [1,null,2] → false', 'Compare left with left and right with right, not just the values.',
    ('new C().isSameTree(tr(1,2),tr(1,null,2))', 'false')),
 ],
 'subtree-of-another-tree': [
  E('Value matches, children don\'t', '[1,2,null,3], [2] → false', 'Node 2 matches by value but has a child: compare whole subtrees.',
    ('new C().isSubtree(tr(1,2,null,3),tr(2))', 'false')),
  E('Root matches by value only', '[1,1], [1] → true', 'Comparing at the root fails; keep searching below instead of returning false.',
    ('new C().isSubtree(tr(1,1),tr(1))', 'true')),
 ],
 'lowest-common-ancestor-of-a-binary-search-tree': [
  E('p is above q', '[6,2,8,0,4], p=2, q=4 → 2', 'A node is its own descendant: the split happens at p itself.',
    ('TreeNode r = tr(6,2,8,0,4); return new C().lowestCommonAncestor(r, H.find(r,2), H.find(r,4)).val;', '2')),
  E('p bigger than q', '[2,1,3], p=3, q=1 → 2', 'Don\'t assume p < q: move only when both are on the same side.',
    ('TreeNode r = tr(2,1,3); return new C().lowestCommonAncestor(r, H.find(r,3), H.find(r,1)).val;', '2')),
 ],
 'binary-tree-level-order-traversal': [
  E('Empty tree', '[] → []', 'Return before queueing the root: ArrayDeque rejects null.',
    ('new C().levelOrder(tr())', '[]')),
  E('Uneven levels', '[1,2,3,4] → [[1],[2,3],[4]]', 'Read q.size() once before the inner loop; the queue grows while you process it.',
    ('new C().levelOrder(tr(1,2,3,4))', '[[1],[2,3],[4]]')),
 ],
 'binary-tree-right-side-view': [
  E('Empty tree', '[] → []', 'Return before queueing the root: ArrayDeque rejects null.',
    ('new C().rightSideView(tr())', '[]')),
  E('A left node shows', '[1,2,3,4] → [1,3,4]', 'Following only right children stops at 3 and misses 4.',
    ('new C().rightSideView(tr(1,2,3,4))', '[1,3,4]')),
 ],
 'count-good-nodes-in-binary-tree': [
  E('Negative root', '[-5] → 1', 'Start the max at root.val, not 0, or the root isn\'t counted.',
    ('new C().goodNodes(tr(-5))', '1')),
  E('Equal to the max', '[3,3] → 2', 'Use >=: a node equal to the path max is still good.',
    ('new C().goodNodes(tr(3,3))', '2')),
  E('Bigger than its parent only', '[3,1,null,2] → 1', 'Pass the path max down; comparing with the parent counts 2 as good.',
    ('new C().goodNodes(tr(3,1,null,2))', '1')),
 ],
 'validate-binary-search-tree': [
  E('Grandchild breaks the rule', '[5,4,6,null,null,3,7] → false', '3 is fine under 6 but smaller than 5: pass the bounds down.',
    ('new C().isValidBST(tr(5,4,6,null,null,3,7))', 'false')),
  E('Equal values', '[1,1] → false', 'A BST needs strictly smaller and larger: reject with <= and >=.',
    ('new C().isValidBST(tr(1,1))', 'false')),
  E('Integer.MAX_VALUE node', '[2147483647] → true', 'Use long bounds: an int MAX_VALUE bound rejects it.',
    ('new C().isValidBST(tr(2147483647))', 'true')),
 ],
 'kth-smallest-element-in-a-bst': [
  E('k is the largest', '[2,1,3], k=3 → 3', 'The last node visited is the answer: k is 1-based, so count the node first, then compare with k.',
    ('new C().kthSmallest(tr(2,1,3),3)', '3')),
  E('No left child', '[1,null,2], k=2 → 2', 'After visiting a node, go to its right child, or right subtrees are skipped.',
    ('new C().kthSmallest(tr(1,null,2),2)', '2')),
 ],
 'construct-binary-tree-from-preorder-and-inorder-traversal': [
  E('Only left children', 'pre=[1,2,3], in=[3,2,1] → [1,2,null,3]', 'Each root sits at the end of its range, so the right range is empty.',
    ('new C().buildTree(a(1,2,3),a(3,2,1))', '[1,2,null,3]')),
  E('Only right children', 'pre=[1,2,3], in=[1,2,3] → [1,null,2,null,3]', 'Each left range is empty (lo > hi): return null without using a preorder value.',
    ('new C().buildTree(a(1,2,3),a(1,2,3))', '[1,null,2,null,3]')),
 ],
 'binary-tree-maximum-path-sum': [
  E('All negative', '[-2,-1] → -1', 'best starts at MIN_VALUE, not 0; the answer is the largest single value.',
    ('new C().maxPathSum(tr(-2,-1))', '-1')),
  E('Path forks at a node', '[1,2,3] → 6', '2-1-3 counts toward best, but only one side is returned upward.',
    ('new C().maxPathSum(tr(1,2,3))', '6')),
  E('Negative branch', '[1,-2,3] → 4', 'Clamp each gain at 0, so the path skips −2.',
    ('new C().maxPathSum(tr(1,-2,3))', '4')),
 ],
 'serialize-and-deserialize-binary-tree': [
  E('Empty tree', '[] → []', 'serialize writes only a null marker; deserialize must read it back as null.',
    ('C c = new C(); return c.deserialize(c.serialize(tr()));', 'null')),
  E('Only a right child', '[1,null,2] → [1,null,2]', 'Without null markers, preorder "1,2" can\'t tell left from right.',
    ('C c = new C(); return c.deserialize(c.serialize(tr(1,null,2)));', '[1,null,2]')),
  E('Negative, multi-digit values', '[-1,null,-20] → [-1,null,-20]', 'Split on the delimiter: "-20" is one token, not three characters.',
    ('C c = new C(); return c.deserialize(c.serialize(tr(-1,null,-20)));', '[-1,null,-20]')),
 ],
})

# ── Tries ─────────────────────────────────────────────────────────────────────
EDGES.update({
 'implement-trie-prefix-tree': [
  E('Prefix that isn\'t a word', 'insert apple; search app → false', 'search must check the end flag; startsWith("app") is true.',
    ('C t = new C(); t.insert("apple"); return List.of(t.search("app"), t.startsWith("app"));', '[false,true]')),
  E('Prefix longer than any word', 'insert app; startsWith apple → false', 'The path runs out at "app": return false as soon as a child is missing.',
    ('C t = new C(); t.insert("app"); return t.startsWith("apple");', 'false')),
 ],
 'design-add-and-search-words-data-structure': [
  E('Pattern stops early', 'add bad; search ba → false', 'At the pattern\'s end return the end flag, not true.',
    ('C d = new C(); d.addWord("bad"); return d.search("ba");', 'false')),
  E('Dot must try every child', 'add ab, cd; search .d → true', 'Going only into the first child (a) misses "cd".',
    ('C d = new C(); d.addWord("ab"); d.addWord("cd"); return d.search(".d");', 'true')),
 ],
 'word-search-ii': [
  E('Same word on two paths', '["aa"], ["a"] → ["a"]', 'Clear node.word after adding it, or "a" is added once per cell.',
    ('new C().findWords(cg("aa"), sa("a"))', '~[a]')),
  E('Word needs a cell twice', '["a","a"], ["aaa"] → []', 'Mark the cell while it\'s on the path, so one a isn\'t used twice.',
    ('new C().findWords(cg("a","a"), sa("aaa"))', '~[]')),
  E('Two words share cells', '["ab"], ["ab","ba"] → ["ab","ba"]', 'Restore each cell after its DFS, or "ba" can\'t reuse the a from "ab".',
    ('new C().findWords(cg("ab"), sa("ab","ba"))', '~[ab,ba]')),
  E('One word is a prefix of another', '["ab"], ["a","ab"] → ["a","ab"]', 'Keep going after a found word; a longer one may continue from it.',
    ('new C().findWords(cg("ab"), sa("a","ab"))', '~[a,ab]')),
 ],
})

# ── Heap / Priority Queue ─────────────────────────────────────────────────────
EDGES.update({
 'kth-largest-element-in-a-stream': [
  E('Fewer than k to start', 'k=2, [1]; add(3) → 1', 'Trim only when size > k; the heap may start short.',
    ('C c = new C(2, a(1)); return c.add(3);', '1')),
  E('Duplicates count', 'k=2, [5,5]; add(1) → 5', 'Both 5s stay in the heap; the k-th largest counts repeats.',
    ('C c = new C(2, a(5,5)); return c.add(1);', '5')),
 ],
 'last-stone-weight': [
  E('One stone', '[1] → 1', 'The loop needs two stones; a single stone is returned as is.',
    ('new C().lastStoneWeight(a(1))', '1')),
  E('Everything cancels', '[3,3] → 0', 'Return 0 when the heap ends empty; peek() would give null.',
    ('new C().lastStoneWeight(a(3,3))', '0')),
 ],
 'k-closest-points-to-origin': [
  E('k equals n', '[[0,1],[1,0]], k=2 → [[0,1],[1,0]]', 'The heap never grows past k, so nothing is polled; return all points.',
    ('new C().kClosest(new int[][]{{0,1},{1,0}},2)', '≈[[0,1],[1,0]]')),
  E('Negative coordinates', '[[-2,2],[1,3]], k=1 → [[-2,2]]', 'Square each coordinate: −2 is as far as 2 (8 < 10).',
    ('new C().kClosest(new int[][]{{-2,2},{1,3}},1)', '≈[[-2,2]]')),
 ],
 'kth-largest-element-in-an-array': [
  E('All values equal', '[2,2,2,2], k=2 → 2', 'Duplicates count: the 2nd largest of four 2s is still 2.',
    ('new C().findKthLargest(a(2,2,2,2),2)', '2')),
  E('k = n', '[3,1,2], k=3 → 1', 'The k-th largest sits at index n − k in ascending order: here index 0.',
    ('new C().findKthLargest(a(3,1,2),3)', '1')),
 ],
 'task-scheduler': [
  E('No cooldown', '["A","A","B"], n=0 → 3', 'The formula gives 2; take the max with the task count.',
    ('new C().leastInterval("AAB".toCharArray(),0)', '3')),
  E('Tie for most frequent', '["A","A","A","B","B","B"], n=2 → 8', 'A and B both appear 3 times, so the last row holds 2 tasks.',
    ('new C().leastInterval("AAABBB".toCharArray(),2)', '8')),
 ],
 'design-twitter': [
  E('Own tweets, no follows', 'post(1,5); feed(1) → [5]', 'Add the user to the set of people whose tweets you merge.',
    ('C t = new C(); t.postTweet(1,5); return t.getNewsFeed(1);', '[5]')),
  E('Unfollow someone not followed', 'unfollow(1,2); feed(1) → []', 'The follow set may not exist yet; unfollow must not throw.',
    ('C t = new C(); t.unfollow(1,2); return t.getNewsFeed(1);', '[]')),
  E('Follow yourself', 'follow(1,1); post(1,5); feed(1) → [5]', 'Users go in a set, so your own tweets aren\'t merged twice.',
    ('C t = new C(); t.follow(1,1); t.postTweet(1,5); return t.getNewsFeed(1);', '[5]')),
  E('More than 10 tweets', '12 posts by 1; feed(1) → 11 down to 2', 'Stop after 10, newest first.',
    ('C t = new C(); for (int i = 0; i < 12; i++) t.postTweet(1, i); return t.getNewsFeed(1);', '[11,10,9,8,7,6,5,4,3,2]')),
 ],
 'find-median-from-data-stream': [
  E('Even count', 'add 1, 2 → 1.5', 'Average the two tops with 2.0; integer division gives 1.',
    ('C m = new C(); m.addNum(1); m.addNum(2); return m.findMedian();', '1.5')),
  E('Rising numbers', 'add 1, 2, 3 → 2.0', 'Route each number through small, then large, or 3 stays in small and the halves cross.',
    ('C m = new C(); m.addNum(1); m.addNum(2); m.addNum(3); return m.findMedian();', '2.0')),
 ],
})

# ── Backtracking ──────────────────────────────────────────────────────────────
EDGES.update({
 'subsets': [
  E('One number', '[0] → [[],[0]]', 'The empty subset counts: the path that skips everything adds it.',
    ('new C().subsets(a(0))', '~[[],[0]]')),
  E('Two numbers', '[1,2] → [[],[1],[2],[1,2]]', 'Add a copy of cur; the same list keeps changing and ends up [].',
    ('new C().subsets(a(1,2))', '~[[],[1],[2],[1,2]]')),
 ],
 'combination-sum': [
  E('Nothing fits', '[2], t=1 → []', '2 > 1, so the sorted loop breaks at once and the result stays empty.',
    ('new C().combinationSum(a(2),1)', '~[]')),
  E('One number, reused', '[3], t=9 → [[3,3,3]]', 'Recurse with j, not j + 1, so 3 can be picked again.',
    ('new C().combinationSum(a(3),9)', '~[[3,3,3]]')),
  E('Same numbers, other order', '[2,3], t=5 → [[2,3]]', 'Start each loop at start, not 0, or [3,2] is added too.',
    ('new C().combinationSum(a(2,3),5)', '~[[2,3]]')),
 ],
 'permutations': [
  E('Three numbers', '[1,2,3] → 6 permutations', 'Undo each swap after recursing, or later branches start scrambled and repeat.',
    ('new C().permute(a(1,2,3))', '~[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]')),
 ],
 'subsets-ii': [
  E('All the same', '[2,2,2] → [[],[2],[2,2],[2,2,2]]', 'Skip with i > start, not i > 0: the first 2 at each level is allowed.',
    ('new C().subsetsWithDup(a(2,2,2))', '~[[],[2],[2,2],[2,2,2]]')),
  E('Duplicates apart', '[2,1,2] → [[],[1],[1,2],[1,2,2],[2],[2,2]]', 'Sort first, or the two 2s aren\'t adjacent and [1,2] shows up twice.',
    ('new C().subsetsWithDup(a(2,1,2))', '~[[],[1],[1,2],[1,2,2],[2],[2,2]]')),
 ],
 'combination-sum-ii': [
  E('Equal values in one answer', '[1,1,6], t=8 → [[1,1,6]]', 'Skip with i > start, not i > 0, or [1,1,6] is lost.',
    ('new C().combinationSum2(a(1,1,6),8)', '~[[1,1,6]]')),
  E('Same combination twice', '[2,2,1], t=3 → [[1,2]]', 'Skip equal values at the same level, or [1,2] appears twice.',
    ('new C().combinationSum2(a(2,2,1),3)', '~[[1,2]]')),
  E('No reuse', '[2], t=4 → []', 'Recurse with i + 1: each candidate once, so 2 + 2 isn\'t allowed.',
    ('new C().combinationSum2(a(2),4)', '~[]')),
 ],
 'word-search': [
  E('One cell', '[["a"]], "a" → true', 'Check i == word.length() before the bounds, so a word ending at the edge succeeds.',
    ('new C().exist(cg("a"),"a")', 'true')),
  E('Word needs a cell twice', '["ABCE","SFCS","ADEE"], "ABCB" → false', 'Mark the cell while it\'s on the path, so B isn\'t used again.',
    ('new C().exist(cg("ABCE","SFCS","ADEE"),"ABCB")', 'false')),
 ],
 'palindrome-partitioning': [
  E('Two equal letters', '"aa" → [["a","a"],["aa"]]', 'A two-letter piece is a palindrome when the letters match (j − i < 2).',
    ('new C().partition("aa")', '~[[a,a],[aa]]')),
  E('Whole string', '"efe" → [["e","f","e"],["efe"]]', 'pal[0][2] needs pal[1][1]: fill the table from the bottom row up.',
    ('new C().partition("efe")', '~[[e,f,e],[efe]]')),
 ],
 'letter-combinations-of-a-phone-number': [
  E('Empty input', '"" → []', 'Return [], not [""]: skip the DFS when digits is empty.',
    ('new C().letterCombinations("")', '[]')),
  E('Four-letter key', '"7" → ["p","q","r","s"]', '7 and 9 have four letters; a fixed 3-letter loop drops s and z.',
    ('new C().letterCombinations("7")', '~[p,q,r,s]')),
 ],
 'n-queens': [
  E('No solution', 'n=3 → []', 'Every branch dead-ends; return an empty list, never a partial board.',
    ('new C().solveNQueens(3)', '~[]')),
  E('Smallest real board', 'n=4 → 2 boards', 'r − c goes negative (row 0, col 3): shift it by n before indexing.',
    ('new C().solveNQueens(4).size()', '2')),
 ],
})

# ── Graphs ────────────────────────────────────────────────────────────────────
_SURR = 'char[][] b = cg(%s); new C().solve(b); List<String> r = new ArrayList<>(); for (char[] x : b) r.add(new String(x)); return r;'
_ORDER = ('int n = %d; int[][] pr = new int[][]{%s}; int[] o = new C().findOrder(n, pr); if (o.length != n) return "len " + o.length; '
          'int[] pos = new int[n]; for (int i = 0; i < n; i++) pos[o[i]] = i; for (int[] p : pr) if (pos[p[1]] > pos[p[0]]) return "bad"; return "ok";')
EDGES.update({
 'number-of-islands': [
  E('Diagonal land', '["101","010","101"] → 5', 'Diagonals don\'t connect: flood only up, down, left and right.',
    ('new C().numIslands(cg("101","010","101"))', '5')),
  E('Island joins below', '["101","111"] → 1', 'Row 0 looks like two islands; the flood fill sinks both ends at once.',
    ('new C().numIslands(cg("101","111"))', '1')),
 ],
 'clone-graph': [
  E('Empty graph', 'null → null', 'Return null before making a copy.',
    ('new C().cloneGraph(null)', 'null')),
  E('One node', '[[]] → [[]]', 'No neighbours to visit; the copy is just a new node with the same value.',
    ('H.graphStr(new C().cloneGraph(graph(new int[][]{{}})))', '[[]]')),
  E('Two nodes in a cycle', '[[2],[1]] → [[2],[1]]', 'Put the copy in the map before visiting neighbours, or 1 → 2 → 1 never ends.',
    ('Node g = graph(new int[][]{{2},{1}}); Node c = new C().cloneGraph(g); return (c != g) + " " + H.graphStr(c);', 'true [[2],[1]]')),
 ],
 'max-area-of-island': [
  E('No land', '[[0,0,0]] → 0', 'best starts at 0 and stays there.',
    ('new C().maxAreaOfIsland(new int[][]{{0,0,0}})', '0')),
  E('L-shaped island', '[[1,1],[1,0]] → 3', 'Sink each cell before recursing, or neighbours count each other.',
    ('new C().maxAreaOfIsland(new int[][]{{1,1},{1,0}})', '3')),
 ],
 'pacific-atlantic-water-flow': [
  E('One cell', '[[1]] → [[0,0]]', 'It touches both oceans directly, so both searches mark it.',
    ('new C().pacificAtlantic(new int[][]{{1}})', '~[[0,0]]')),
  E('Flat ground', '[[1,1],[1,1]] → all 4 cells', 'Water flows to equal heights: climb to >= neighbours, not just >.',
    ('new C().pacificAtlantic(new int[][]{{1,1},{1,1}})', '~[[0,0],[0,1],[1,0],[1,1]]')),
 ],
 'surrounded-regions': [
  E('O on the border', '["OOO","OXO","OOO"] → unchanged', 'Border Os are safe, so nothing flips.',
    (_SURR % '"OOO","OXO","OOO"', '[OOO,OXO,OOO]')),
  E('Inner O linked to the border', '["XXX","XOO","XXX"] → unchanged', 'The middle O touches no edge, but it links to one that does, so it stays.',
    (_SURR % '"XXX","XOO","XXX"', '[XXX,XOO,XXX]')),
 ],
 'rotting-oranges': [
  E('No fresh oranges', '[[0,2]] → 0', 'The loop needs fresh > 0, so no minute is counted.',
    ('new C().orangesRotting(new int[][]{{0,2}})', '0')),
  E('Last orange rots', '[[2,1,1]] → 2', 'Stop when fresh hits 0, or one more empty round adds a minute.',
    ('new C().orangesRotting(new int[][]{{2,1,1}})', '2')),
  E('Orange out of reach', '[[2,0,1]] → -1', 'fresh is still 1 when the queue empties: return −1, not the minutes.',
    ('new C().orangesRotting(new int[][]{{2,0,1}})', '-1')),
  E('Nothing rotten', '[[1]] → -1', 'The queue starts empty while fresh = 1.',
    ('new C().orangesRotting(new int[][]{{1}})', '-1')),
 ],
 'walls-and-gates': [
  E('No gates', '[[INF]] → [[INF]]', 'The queue starts empty, so every room stays INF.',
    ('int[][] g = new int[][]{{2147483647}}; new C().wallsAndGates(g); return g;', '[[2147483647]]')),
  E('Room walled off', '[[INF,-1],[-1,0]] → unchanged', 'Step only into cells still INF; walls stop the search.',
    ('int[][] g = new int[][]{{2147483647,-1},{-1,0}}; new C().wallsAndGates(g); return g;', '[[2147483647,-1],[-1,0]]')),
  E('Two gates', '[[0,INF,INF,0]] → [[0,1,1,0]]', 'Start BFS from every gate at once, so each room gets the nearest one.',
    ('int[][] g = new int[][]{{0,2147483647,2147483647,0}}; new C().wallsAndGates(g); return g;', '[[0,1,1,0]]')),
 ],
 'course-schedule': [
  E('Two-course cycle', 'n=2, [[1,0],[0,1]] → false', 'Both have in-degree 1, so nothing starts: taken = 0 < 2.',
    ('new C().canFinish(2,new int[][]{{1,0},{0,1}})', 'false')),
  E('Cycle away from course 0', 'n=3, [[1,2],[2,1]] → false', 'Course 0 is free, but 1 and 2 never reach in-degree 0.',
    ('new C().canFinish(3,new int[][]{{1,2},{2,1}})', 'false')),
  E('Two paths, no cycle', 'n=4, [[1,0],[2,0],[3,1],[3,2]] → true', 'Course 3 is reached twice; with DFS, "visited" isn\'t "on the current path".',
    ('new C().canFinish(4,new int[][]{{1,0},{2,0},{3,1},{3,2}})', 'true')),
 ],
 'course-schedule-ii': [
  E('Edge direction', 'n=2, [[1,0]] → [0,1]', '[a, b] means b first: the edge goes 0 → 1.',
    ('new C().findOrder(2,new int[][]{{1,0}})', '[0,1]')),
  E('Cycle', 'n=2, [[1,0],[0,1]] → []', 'Return an empty array, not the partial order.',
    ('new C().findOrder(2,new int[][]{{1,0},{0,1}})', '[]')),
  E('Course with no edges', 'n=3, [[1,0]] → e.g. [0,2,1]', 'Course 2 has in-degree 0 from the start and must still be in the order.',
    (_ORDER % (3, '{1,0}'), 'ok')),
 ],
 'redundant-connection': [
  E('Triangle', '[[1,2],[2,3],[3,1]] → [3,1]', 'Nodes are 1..n: size parent n + 1, or node 3 is out of bounds.',
    ('new C().findRedundantConnection(new int[][]{{1,2},{2,3},{3,1}})', '[3,1]')),
  E('Edges after the cycle', '[[1,2],[2,3],[3,4],[1,4],[1,5]] → [1,4]', 'The first union that fails is the cycle\'s last edge; [1,5] comes later.',
    ('new C().findRedundantConnection(new int[][]{{1,2},{2,3},{3,4},{1,4},{1,5}})', '[1,4]')),
 ],
 'number-of-connected-components-in-an-undirected-graph': [
  E('No edges', 'n=4, [] → 4', 'count starts at n: each lone node is a component.',
    ('new C().countComponents(4,new int[][]{})', '4')),
  E('Edge inside a component', 'n=3, [[0,1],[1,2],[0,2]] → 1', 'Decrement only when the roots differ; [0,2] joins nothing new.',
    ('new C().countComponents(3,new int[][]{{0,1},{1,2},{0,2}})', '1')),
 ],
 'graph-valid-tree': [
  E('One node', 'n=1, [] → true', '0 edges = n − 1, and nothing to connect.',
    ('new C().validTree(1,new int[][]{})', 'true')),
  E('n − 1 edges with a cycle', 'n=4, [[0,1],[1,2],[2,0]] → false', 'The edge count passes, but [2,0] joins nodes already connected and 3 is left out.',
    ('new C().validTree(4,new int[][]{{0,1},{1,2},{2,0}})', 'false')),
  E('Two pieces', 'n=4, [[0,1],[2,3]] → false', 'Fewer than n − 1 edges can\'t connect everything.',
    ('new C().validTree(4,new int[][]{{0,1},{2,3}})', 'false')),
 ],
 'word-ladder': [
  E('endWord not in the list', 'hit → cog, list without cog → 0', 'Return 0 before searching; no path can end on a word outside the list.',
    ('new C().ladderLength("hit","cog",ls("hot","dot","dog","lot","log"))', '0')),
  E('One change', '"a" → "c", ["a","b","c"] → 2', 'The answer counts words, begin included: a, c is 2.',
    ('new C().ladderLength("a","c",ls("a","b","c"))', '2')),
 ],
})

# ── Advanced Graphs ───────────────────────────────────────────────────────────
_ALIEN = ('String[] w = sa(%s); String o = new C().alienOrder(w); java.util.Set<Character> all = new java.util.HashSet<>(); '
          'for (String x : w) for (char ch : x.toCharArray()) all.add(ch); if (o.length() != all.size()) return "len"; '
          'for (int i = 0; i + 1 < w.length; i++) for (int j = 0; j < Math.min(w[i].length(), w[i + 1].length()); j++) '
          'if (w[i].charAt(j) != w[i + 1].charAt(j)) { if (o.indexOf(w[i].charAt(j)) > o.indexOf(w[i + 1].charAt(j))) return "bad"; break; } return "ok";')
EDGES.update({
 'reconstruct-itinerary': [
  E('Smallest next airport is a dead end', 'JFK-KUL, JFK-NRT, NRT-JFK → JFK,NRT,JFK,KUL', 'Greedy takes KUL and gets stuck; adding airports in post-order puts it last.',
    ('new C().findItinerary(lls(sa("JFK","KUL"),sa("JFK","NRT"),sa("NRT","JFK")))', '[JFK,NRT,JFK,KUL]')),
  E('Same ticket twice', 'JFK-ATL ×2, ATL-JFK → JFK,ATL,JFK,ATL', 'Keep destinations in a heap or list; a set drops the second ticket.',
    ('new C().findItinerary(lls(sa("JFK","ATL"),sa("ATL","JFK"),sa("JFK","ATL")))', '[JFK,ATL,JFK,ATL]')),
 ],
 'min-cost-to-connect-all-points': [
  E('One point', '[[0,0]] → 0', 'Nothing to connect: dist[0] = 0 is the only cost added.',
    ('new C().minCostConnectPoints(new int[][]{{0,0}})', '0')),
  E('Two points', '[[0,0],[2,3]] → 5', 'Cost is |dx| + |dy|, not the straight-line distance.',
    ('new C().minCostConnectPoints(new int[][]{{0,0},{2,3}})', '5')),
 ],
 'network-delay-time': [
  E('Only the source', '[], n=1, k=1 → 0', 'The source is reached at time 0, so the answer is 0, not −1.',
    ('new C().networkDelayTime(new int[][]{},1,1)', '0')),
  E('Node can\'t be reached', '[[1,2,1]], n=2, k=2 → -1', 'Edges are one-way: 2 never reaches 1, so reached < n.',
    ('new C().networkDelayTime(new int[][]{{1,2,1}},2,2)', '-1')),
  E('Two hops beat one', '[[1,2,1],[2,3,2],[1,3,4]], n=3, k=1 → 3', 'Node 3 is queued at 4 and at 3; skip the stale 4 once 3 is final.',
    ('new C().networkDelayTime(new int[][]{{1,2,1},{2,3,2},{1,3,4}},3,1)', '3')),
 ],
 'swim-in-rising-water': [
  E('High starting cell', '[[3,2],[0,1]] → 3', 'You can\'t leave before t reaches grid[0][0]: start the heap at 3, not 0.',
    ('new C().swimInWater(new int[][]{{3,2},{0,1}})', '3')),
  E('Max, not sum', '[[0,2],[1,3]] → 3', 'The time is the highest cell on the path, not the total.',
    ('new C().swimInWater(new int[][]{{0,2},{1,3}})', '3')),
 ],
 'alien-dictionary': [
  E('Word before its prefix', '["abc","ab"] → ""', 'A longer word can\'t come before its own prefix: return "".',
    ('new C().alienOrder(sa("abc","ab"))', '')),
  E('Contradiction', '["z","x","z"] → ""', 'z < x and x < z form a cycle, so fewer letters come out than exist.',
    ('new C().alienOrder(sa("z","x","z"))', '')),
  E('Only the first difference counts', '["ca","ab"] → e.g. "cab"', 'Only c < a is known; stop at the first differing letter, so a < b isn\'t.',
    (_ALIEN % '"ca","ab"', 'ok')),
  E('Letter never compared', '["ab","ac"] → e.g. "abc"', 'a is never ordered but must still appear in the output.',
    (_ALIEN % '"ab","ac"', 'ok')),
 ],
 'cheapest-flights-within-k-stops': [
  E('No stops allowed', '[[0,1,100],[1,2,100],[0,2,500]], k=0 → 500', 'Relax from last round\'s copy; in place, 0→1→2 sneaks in at 200.',
    ('new C().findCheapestPrice(3,new int[][]{{0,1,100},{1,2,100},{0,2,500}},0,2,0)', '500')),
  E('One stop', '[[0,1,100],[1,2,100],[0,2,500]], k=1 → 200', 'k stops means k + 1 flights, so 0→1→2 is allowed.',
    ('new C().findCheapestPrice(3,new int[][]{{0,1,100},{1,2,100},{0,2,500}},0,2,1)', '200')),
  E('No route', '[[0,1,100]], src=0, dst=2 → -1', 'prices[dst] stays at INF: return −1.',
    ('new C().findCheapestPrice(3,new int[][]{{0,1,100}},0,2,1)', '-1')),
 ],
})

# ── 1-D Dynamic Programming ───────────────────────────────────────────────────
EDGES.update({
 'climbing-stairs': [
  E('One step', 'n=1 → 1', 'The loop from 2 never runs; b already holds ways(1) = 1.',
    ('new C().climbStairs(1)', '1')),
  E('Two steps', 'n=2 → 2', 'Starting from ways(0) = 1 and ways(1) = 1 gives 1+1 or 2.',
    ('new C().climbStairs(2)', '2')),
  E('Largest n', 'n=45 → 1836311903', 'Just under 2³¹: an int holds it, but n = 46 would overflow.',
    ('new C().climbStairs(45)', '1836311903')),
 ],
 'min-cost-climbing-stairs': [
  E('Two stairs', '[5,1] → 1', 'You may start on stair 1, so both first stairs seed the DP.',
    ('new C().minCostClimbingStairs(a(5,1))', '1')),
  E('Top is past the end', '[10,15,20] → 15', 'You don\'t pay to stand on the top: return min of the last two.',
    ('new C().minCostClimbingStairs(a(10,15,20))', '15')),
 ],
 'house-robber': [
  E('One house', '[5] → 5', 'prev2 + x takes it; there\'s no dp[i − 2] to read.',
    ('new C().rob(a(5))', '5')),
  E('Skip two in a row', '[2,1,1,2] → 4', 'Every other house gives 3; robbing the first and last gives 4.',
    ('new C().rob(a(2,1,1,2))', '4')),
 ],
 'house-robber-ii': [
  E('One house', '[7] → 7', 'Both ranges 0..n−2 and 1..n−1 are empty: return nums[0] first.',
    ('new C().rob(a(7))', '7')),
  E('Richest at both ends', '[2,3,2] → 3', 'First and last are neighbours, so 2 + 2 isn\'t allowed.',
    ('new C().rob(a(2,3,2))', '3')),
 ],
 'longest-palindromic-substring': [
  E('Even-length palindrome', '"cbbd" → "bb"', 'Expand from (i, i + 1) too, not only from (i, i).',
    ('new C().longestPalindrome("cbbd")', 'bb')),
  E('Whole string', '"racecar" → "racecar"', 'Expansion stops at the ends: check l >= 0 and r < n before comparing.',
    ('new C().longestPalindrome("racecar")', 'racecar')),
 ],
 'palindromic-substrings': [
  E('No repeats', '"abc" → 3', 'Each single letter counts, so the answer is at least n.',
    ('new C().countSubstrings("abc")', '3')),
  E('All the same letter', '"aaa" → 6', 'Count every step of every expansion, odd and even centres.',
    ('new C().countSubstrings("aaa")', '6')),
 ],
 'decode-ways': [
  E('Leading zero', '"06" → 0', 'A 0 can\'t start a code, so that position adds no ways.',
    ('new C().numDecodings("06")', '0')),
  E('Zero after 1', '"10" → 1', 'A 0 only works as the second digit of 10 or 20.',
    ('new C().numDecodings("10")', '1')),
  E('Zero after 3', '"30" → 0', '30 isn\'t a letter and 0 alone isn\'t either.',
    ('new C().numDecodings("30")', '0')),
  E('Pair above 26', '"27" → 1', 'Only 2, 7: the pair check must stop at 26.',
    ('new C().numDecodings("27")', '1')),
 ],
 'coin-change': [
  E('Amount 0', '[1], 0 → 0', 'dp[0] = 0: no coins needed.',
    ('new C().coinChange(a(1),0)', '0')),
  E('Can\'t be made', '[2], 3 → -1', 'dp[3] stays at amount + 1, the "infinity": return −1.',
    ('new C().coinChange(a(2),3)', '-1')),
  E('Greedy fails', '[1,3,4], 6 → 2', 'Biggest first gives 4+1+1; DP finds 3+3.',
    ('new C().coinChange(a(1,3,4),6)', '2')),
 ],
 'maximum-product-subarray': [
  E('One negative', '[-3] → -3', 'best starts at nums[0], not 0.',
    ('new C().maxProduct(a(-3))', '-3')),
  E('Two negatives', '[-2,3,-4] → 24', 'Keep the min too: −6 becomes the max after × −4.',
    ('new C().maxProduct(a(-2,3,-4))', '24')),
  E('Zero in the middle', '[-2,0,-1] → 0', 'A zero resets both; x on its own as a candidate restarts after it.',
    ('new C().maxProduct(a(-2,0,-1))', '0')),
 ],
 'word-break': [
  E('One word', '"a", ["a"] → true', 'dp[0] (the empty prefix) must be true, or no word can start.',
    ('new C().wordBreak("a",ls("a"))', 'true')),
  E('First match dead-ends', '"cars", ["car","ca","rs"] → true', '"car" leaves "s"; DP keeps "ca" + "rs" alive too.',
    ('new C().wordBreak("cars",ls("car","ca","rs"))', 'true')),
 ],
 'longest-increasing-subsequence': [
  E('All equal', '[7,7,7,7] → 1', 'Strictly increasing: replace the first tail ≥ x, so equal values don\'t extend.',
    ('new C().lengthOfLIS(a(7,7,7,7))', '1')),
  E('tails isn\'t the answer', '[2,5,3,7,1] → 3', 'tails ends as [1,3,7], not a real subsequence; only its length counts.',
    ('new C().lengthOfLIS(a(2,5,3,7,1))', '3')),
 ],
 'partition-equal-subset-sum': [
  E('Odd total', '[1,2] → false', 'An odd sum can\'t split in two: return false before the DP.',
    ('new C().canPartition(a(1,2))', 'false')),
  E('A number used twice', '[1,2,5] → false', 'Loop sums downward, so 2 isn\'t used twice to make 4.',
    ('new C().canPartition(a(1,2,5))', 'false')),
 ],
})

# ── 2-D Dynamic Programming ───────────────────────────────────────────────────
EDGES.update({
 'unique-paths': [
  E('One row', 'm=1, n=5 → 1', 'Only one way: k = 0, so the loop never runs and res stays 1.',
    ('new C().uniquePaths(1,5)', '1')),
  E('Big grid', 'm=23, n=12 → 193536720', 'Partial products pass 2³¹: keep res in a long, multiply before dividing.',
    ('new C().uniquePaths(23,12)', '193536720')),
 ],
 'longest-common-subsequence': [
  E('Order matters', '"abc", "cba" → 1', 'Same letters aren\'t enough; they must appear in the same order.',
    ('new C().longestCommonSubsequence("abc","cba")', '1')),
  E('Repeated letter', '"aa", "a" → 1', 'On a match take the diagonal + 1, not prev[j] + 1, or one a counts twice.',
    ('new C().longestCommonSubsequence("aa","a")', '1')),
 ],
 'best-time-to-buy-and-sell-stock-with-cooldown': [
  E('One day', '[1] → 0', 'hold starts at −∞, so nothing is sold: return max(sold, rest) = 0.',
    ('new C().maxProfit(a(1))', '0')),
  E('Buy right after a sale', '[1,2,1,2] → 1', 'Buying uses yesterday\'s rest, never sold: no buy the day after selling.',
    ('new C().maxProfit(a(1,2,1,2))', '1')),
 ],
 'coin-change-ii': [
  E('Amount 0', '0, [7] → 1', 'dp[0] = 1: choosing no coins is one way.',
    ('new C().change(0,a(7))', '1')),
  E('Order doesn\'t matter', '3, [1,2] → 2', 'Coins in the outer loop count 1+2 and 2+1 once; amounts outer gives 3.',
    ('new C().change(3,a(1,2))', '2')),
 ],
 'target-sum': [
  E('Zeros', '[0,0,1], t=1 → 4', '+0 and −0 are different: the inner loop must reach s = x = 0.',
    ('new C().findTargetSumWays(a(0,0,1),1)', '4')),
  E('Target out of reach', '[100], t=-200 → 0', 'Check |target| ≤ total first, or P is negative.',
    ('new C().findTargetSumWays(a(100),-200)', '0')),
  E('Odd parity', '[1,1], t=1 → 0', 'total + target is odd, so no subset sums to P.',
    ('new C().findTargetSumWays(a(1,1),1)', '0')),
 ],
 'interleaving-string': [
  E('Lengths don\'t add up', '"a", "b", "abc" → false', 'Check m + n == |s3| first.',
    ('new C().isInterleave("a","b","abc")', 'false')),
  E('All empty', '"", "", "" → true', 'dp[0][0] is true: nothing interleaves into nothing.',
    ('new C().isInterleave("","","")', 'true')),
  E('Both strings match', '"aa", "ab", "aaba" → true', 'Taking s1\'s a every time fails at b; DP keeps both choices.',
    ('new C().isInterleave("aa","ab","aaba")', 'true')),
 ],
 'longest-increasing-path-in-a-matrix': [
  E('One cell', '[[1]] → 1', 'Every cell is a path of length 1: best starts at 1.',
    ('new C().longestIncreasingPath(new int[][]{{1}})', '1')),
  E('Equal neighbours', '[[1,1],[1,1]] → 1', 'Strictly increasing: use >, or equal cells loop forever without a visited set.',
    ('new C().longestIncreasingPath(new int[][]{{1,1},{1,1}})', '1')),
 ],
 'distinct-subsequences': [
  E('t longer than s', '"abc", "abcd" → 0', 'dp[m] never gets filled; return 0.',
    ('new C().numDistinct("abc","abcd")', '0')),
  E('Same letter, many places', '"aaa", "a" → 3', 'Each position counts separately.',
    ('new C().numDistinct("aaa","a")', '3')),
  E('Letter used twice', '"aa", "aa" → 1', 'Go through j downward, or one a in s fills two places of t.',
    ('new C().numDistinct("aa","aa")', '1')),
 ],
 'edit-distance': [
  E('One word empty', '"", "abc" → 3', 'Base row: turning "" into each prefix costs its length.',
    ('new C().minDistance("","abc")', '3')),
  E('One letter differs', '"ab", "ac" → 1', 'Replace is one step (the diagonal); delete + insert would be 2.',
    ('new C().minDistance("ab","ac")', '1')),
 ],
 'burst-balloons': [
  E('One balloon', '[7] → 7', 'Outside counts as 1: pad both ends with 1.',
    ('new C().maxCoins(a(7))', '7')),
  E('Two balloons', '[1,5] → 10', 'Pick the last balloon to burst in each range (5), so 1 earns 1·1·5 first.',
    ('new C().maxCoins(a(1,5))', '10')),
 ],
 'regular-expression-matching': [
  E('Star matches nothing', '"b", "a*b" → true', 'x* can match zero characters: skip two pattern places.',
    ('new C().isMatch("b","a*b")', 'true')),
  E('Prefix only', '"aa", "a" → false', 'The pattern must cover the whole string, not just its start.',
    ('new C().isMatch("aa","a")', 'false')),
  E('Dot star', '"ab", ".*" → true', '.* matches any run of characters, even different ones.',
    ('new C().isMatch("ab",".*")', 'true')),
 ],
})

# ── Greedy ────────────────────────────────────────────────────────────────────
EDGES.update({
 'maximum-subarray': [
  E('All negative', '[-3,-1,-2] → -1', 'Start best at nums[0], not 0.',
    ('new C().maxSubArray(a(-3,-1,-2))', '-1')),
  E('Restart after a drop', '[5,-10,6] → 6', 'When cur + x < x, start fresh at x instead of carrying −5.',
    ('new C().maxSubArray(a(5,-10,6))', '6')),
 ],
 'jump-game': [
  E('One index', '[0] → true', 'You start on the last index: goal starts at 0.',
    ('new C().canJump(a(0))', 'true')),
  E('Zero you can jump over', '[2,0,0] → true', 'A 0 only blocks you if nothing before it reaches past it.',
    ('new C().canJump(a(2,0,0))', 'true')),
  E('Stuck on a zero', '[3,2,1,0,4] → false', 'Every path lands on index 3; goal never moves below 4.',
    ('new C().canJump(a(3,2,1,0,4))', 'false')),
 ],
 'jump-game-ii': [
  E('Already there', '[0] → 0', 'The loop needs r < n − 1, so with one index no jump is counted.',
    ('new C().jump(a(0))', '0')),
  E('Best jump isn\'t the longest', '[2,3,0,1,4] → 2', 'Take the farthest reach of the whole range [1,2], which is index 1\'s.',
    ('new C().jump(a(2,3,0,1,4))', '2')),
 ],
 'gas-station': [
  E('Not enough gas', 'gas=[2,3,4], cost=[3,4,3] → -1', 'total < 0: return −1 whatever start ended up as.',
    ('new C().canCompleteCircuit(a(2,3,4),a(3,4,3))', '-1')),
  E('Start is the last station', 'gas=[5,1,2,3,4], cost=[4,4,1,5,1] → 4', 'The tank fails at 3, so start = 4; total ≥ 0 proves the wrap-around works.',
    ('new C().canCompleteCircuit(a(5,1,2,3,4),a(4,4,1,5,1))', '4')),
 ],
 'hand-of-straights': [
  E('Size doesn\'t divide', '[1,2,3,4,5], 4 → false', 'Check hand.length % groupSize first.',
    ('new C().isNStraightHand(a(1,2,3,4,5),4)', 'false')),
  E('Gap in the values', '[8,10,12], 3 → false', '9 is missing: getOrDefault gives 0, fewer than needed.',
    ('new C().isNStraightHand(a(8,10,12),3)', 'false')),
  E('Duplicates', '[1,1,2,2,3,3], 3 → true', 'Start both groups at the smallest card at once: take its count from the next ones.',
    ('new C().isNStraightHand(a(1,1,2,2,3,3),3)', 'true')),
 ],
 'merge-triplets-to-form-target-triplet': [
  E('Every triplet too big somewhere', '[[3,4,5],[4,5,6]], t=[3,2,5] → false', 'Skip a triplet with any value above target; merging never lowers it.',
    ('new C().mergeTriplets(new int[][]{{3,4,5},{4,5,6}},a(3,2,5))', 'false')),
  E('Parts from different triplets', '[[2,5,3],[1,8,4],[1,7,5]], t=[2,7,5] → true', 'No triplet matches alone; 2, 7 and 5 each come from a safe one.',
    ('new C().mergeTriplets(new int[][]{{2,5,3},{1,8,4},{1,7,5}},a(2,7,5))', 'true')),
 ],
 'partition-labels': [
  E('Letter returns at the end', '"eccbbbbdec" → [10]', 'e\'s last index is the end, so close a part only when i reaches the furthest last index.',
    ('new C().partitionLabels("eccbbbbdec")', '[10]')),
  E('All distinct', '"abc" → [1,1,1]', 'Every letter is its own last index, so each closes a part at once.',
    ('new C().partitionLabels("abc")', '[1,1,1]')),
 ],
 'valid-parenthesis-string': [
  E('Star before an opener', '"*(" → false', 'lo is 1 at the end: nothing after "(" can close it.',
    ('new C().checkValidString("*(")', 'false')),
  E('Too many closers', '"())" → false', 'hi < 0 even with every star as "(": fail right away.',
    ('new C().checkValidString("())")', 'false')),
  E('Star must be empty', '"*()" → true', 'Clamp lo at 0, or the star "closes" nothing and lo ends at −1.',
    ('new C().checkValidString("*()")', 'true')),
 ],
})

# ── Intervals ─────────────────────────────────────────────────────────────────
EDGES.update({
 'insert-interval': [
  E('Empty list', '[], [5,7] → [[5,7]]', 'Both loops skip; the new interval is added on its own.',
    ('new C().insert(new int[][]{},a(5,7))', '[[5,7]]')),
  E('Touching', '[[1,2]], [2,3] → [[1,3]]', 'Touching counts: merge while start <= end.',
    ('new C().insert(new int[][]{{1,2}},a(2,3))', '[[1,3]]')),
  E('Goes first', '[[3,5]], [1,2] → [[1,2],[3,5]]', 'The first loop adds nothing; the new interval goes before the rest.',
    ('new C().insert(new int[][]{{3,5}},a(1,2))', '[[1,2],[3,5]]')),
 ],
 'merge-intervals': [
  E('Unsorted input', '[[4,7],[1,4]] → [[1,7]]', 'Sort by start first, or [1,4] is never compared with [4,7].',
    ('new C().merge(new int[][]{{4,7},{1,4}})', '[[1,7]]')),
  E('One inside another', '[[1,10],[2,3]] → [[1,10]]', 'Take the max end: setting it to 3 shrinks the merged interval.',
    ('new C().merge(new int[][]{{1,10},{2,3}})', '[[1,10]]')),
  E('Touching', '[[1,4],[4,5]] → [[1,5]]', 'Touching intervals merge: compare with >=.',
    ('new C().merge(new int[][]{{1,4},{4,5}})', '[[1,5]]')),
 ],
 'non-overlapping-intervals': [
  E('Touching', '[[1,2],[2,3]] → 0', 'Use >= so touching intervals are both kept.',
    ('new C().eraseOverlapIntervals(new int[][]{{1,2},{2,3}})', '0')),
  E('Same interval three times', '[[1,2],[1,2],[1,2]] → 2', 'Copies overlap each other: keep one, remove the rest.',
    ('new C().eraseOverlapIntervals(new int[][]{{1,2},{1,2},{1,2}})', '2')),
  E('Long interval first', '[[1,100],[11,22],[1,11],[2,12]] → 2', 'Sort by end: by start you keep [1,100] and remove 3.',
    ('new C().eraseOverlapIntervals(new int[][]{{1,100},{11,22},{1,11},{2,12}})', '2')),
 ],
 'meeting-rooms': [
  E('No meetings', '[] → true', 'The loop from i = 1 never runs.',
    ('new C().canAttendMeetings(new int[][]{})', 'true')),
  E('Back to back', '[[1,5],[5,8]] → true', 'Strict <: ending at 5 and starting at 5 is fine.',
    ('new C().canAttendMeetings(new int[][]{{1,5},{5,8}})', 'true')),
  E('Unsorted', '[[7,10],[2,4]] → true', 'Sort by start before comparing neighbours.',
    ('new C().canAttendMeetings(new int[][]{{7,10},{2,4}})', 'true')),
 ],
 'meeting-rooms-ii': [
  E('Back to back', '[[1,5],[5,10]] → 1', 'A room freed at 5 is reused at 5: only s < end means still busy.',
    ('new C().minMeetingRooms(new int[][]{{1,5},{5,10}})', '1')),
  E('All nested', '[[1,10],[2,9],[3,8],[4,7]] → 4', 'Every start comes before the first end, so no room is ever freed.',
    ('new C().minMeetingRooms(new int[][]{{1,10},{2,9},{3,8},{4,7}})', '4')),
 ],
 'minimum-interval-to-include-each-query': [
  E('No interval covers it', '[[2,3]], q=[5] → [-1]', 'The heap empties after dropping intervals that end before 5.',
    ('new C().minInterval(new int[][]{{2,3}},a(5))', '[-1]')),
  E('Query on an endpoint', '[[2,4]], q=[4] → [3]', 'Ends are inclusive: drop an interval only when right < q.',
    ('new C().minInterval(new int[][]{{2,4}},a(4))', '[3]')),
  E('Queries out of order', '[[1,1],[1,5]], q=[5,1] → [5,1]', 'Answer in the original order: sort query indices, not the queries.',
    ('new C().minInterval(new int[][]{{1,1},{1,5}},a(5,1))', '[5,1]')),
 ],
})

# ── Math & Geometry ───────────────────────────────────────────────────────────
_ROT = 'int[][] m = new int[][]{%s}; new C().rotate(m); return m;'
_ZERO = 'int[][] m = new int[][]{%s}; new C().setZeroes(m); return m;'
EDGES.update({
 'rotate-image': [
  E('2×2', '[[1,2],[3,4]] → [[3,1],[4,2]]', 'Transpose only c > r, or each pair swaps twice and nothing moves.',
    (_ROT % '{1,2},{3,4}', '[[3,1],[4,2]]')),
 ],
 'spiral-matrix': [
  E('One row', '[[1,2,3]] → [1,2,3]', 'After the top row, top > bottom: the check stops it reading the row back.',
    ('new C().spiralOrder(new int[][]{{1,2,3}})', '[1,2,3]')),
  E('One column', '[[1],[2],[3]] → [1,2,3]', 'After going down, left > right: the check stops it going back up.',
    ('new C().spiralOrder(new int[][]{{1},{2},{3}})', '[1,2,3]')),
 ],
 'set-matrix-zeroes': [
  E('Zero in the corner', '[[0,1],[1,1]] → [[0,0],[0,1]]', 'm[0][0] can\'t flag both row 0 and column 0: firstCol covers the column.',
    (_ZERO % '{0,1},{1,1}', '[[0,0],[0,1]]')),
  E('Zero in row 0', '[[1,0],[1,1]] → [[0,0],[1,0]]', 'Row 0 holds the column markers: clear it last, or every column looks marked.',
    (_ZERO % '{1,0},{1,1}', '[[0,0],[1,0]]')),
 ],
 'happy-number': [
  E('Already 1', '1 → true', 'fast starts at next(1) = 1, so the loop is skipped.',
    ('new C().isHappy(1)', 'true')),
  E('Unhappy', '2 → false', 'It cycles 4 → 16 → … → 4; without cycle detection the loop never ends.',
    ('new C().isHappy(2)', 'false')),
 ],
 'plus-one': [
  E('All nines', '[9,9] → [1,0,0]', 'No digit is below 9: return a new array, one longer, starting with 1.',
    ('new C().plusOne(a(9,9))', '[1,0,0]')),
  E('Nines at the end', '[4,3,9,9] → [4,4,0,0]', 'Stop at the first digit below 9; the 9s after it become 0.',
    ('new C().plusOne(a(4,3,9,9))', '[4,4,0,0]')),
 ],
 'powx-n': [
  E('Zero power', '5.0, n=0 → 1.0', 'res starts at 1 and the loop never runs.',
    ('new C().myPow(5.0,0)', '1.0')),
  E('Negative power', '2.0, n=-2 → 0.25', 'Raise to |n|, then take 1 / result.',
    ('new C().myPow(2.0,-2)', '0.25')),
  E('n = −2³¹', '1.0, n=-2147483648 → 1.0', '−2³¹ can\'t be negated as an int: widen to long first.',
    ('new C().myPow(1.0,-2147483648)', '1.0', 'big')),
 ],
 'multiply-strings': [
  E('Times zero', '"0" × "9999" → "0"', 'Skip leading zeros, but return "0" if nothing is left, not "".',
    ('new C().multiply("0","9999")', '0')),
  E('Carry into a new digit', '"99" × "99" → "9801"', 'm + n slots hold every product; the carry goes to res[i + j].',
    ('new C().multiply("99","99")', '9801')),
 ],
 'detect-squares': [
  E('Repeated point', 'add [3,10],[11,2]×2,[3,2]; count [11,10] → 2', 'Two copies of a corner double the count: multiply the counts.',
    ('C d = new C(); d.add(a(3,10)); d.add(a(11,2)); d.add(a(11,2)); d.add(a(3,2)); return d.count(a(11,10));', '2')),
  E('Same point as the query', 'add [5,5]; count [5,5] → 0', 'dx = dy = 0 passes the diagonal test: skip x == px (no area).',
    ('C d = new C(); d.add(a(5,5)); return d.count(a(5,5));', '0')),
  E('Rectangle, not square', 'add [0,0],[2,0],[0,1]; count [2,1] → 0', '|dx| must equal |dy|: a 2×1 rectangle doesn\'t count.',
    ('C d = new C(); d.add(a(0,0)); d.add(a(2,0)); d.add(a(0,1)); return d.count(a(2,1));', '0')),
 ],
})

# ── Bit Manipulation ──────────────────────────────────────────────────────────
EDGES.update({
 'single-number': [
  E('Negative single', '[-3,7,7] → -3', 'XOR is bitwise, so the sign bit cancels like any other.',
    ('new C().singleNumber(a(-3,7,7))', '-3')),
 ],
 'number-of-1-bits': [
  E('Top bit set', 'n=-3 → 31', 'Loop on n != 0, not n > 0: a set top bit makes n negative.',
    ('new C().hammingWeight(-3)', '31')),
 ],
 'counting-bits': [
  E('n = 0', '0 → [0]', 'The array has n + 1 = 1 slot; the loop from 1 never runs.',
    ('new C().countBits(0)', '[0]')),
  E('Up to a power of two', '8 → [0,1,1,2,1,2,2,3,1]', '8 drops back to one bit: res[8 >> 1] + (8 & 1) = 1.',
    ('new C().countBits(8)', '[0,1,1,2,1,2,2,3,1]')),
 ],
 'reverse-bits': [
  E('Lowest bit only', '1 → -2147483648', 'Bit 0 becomes the sign bit: it prints negative, but the bits are right.',
    ('new C().reverseBits(1)', '-2147483648')),
  E('Sign bit set', '-3 → -1073741825', 'Shift right with >>>, or the sign bit is copied into the top bits.',
    ('new C().reverseBits(-3)', '-1073741825')),
 ],
 'missing-number': [
  E('n itself is missing', '[0,1] → 2', 'Start res at n: indices only go up to n − 1.',
    ('new C().missingNumber(a(0,1))', '2')),
  E('0 is missing', '[1] → 0', 'Everything else cancels, leaving 0.',
    ('new C().missingNumber(a(1))', '0')),
 ],
 'sum-of-two-integers': [
  E('Negative plus positive', '-1, 1 → 0', 'The carry runs off the top bit; Java\'s 32-bit wrap ends the loop.',
    ('new C().getSum(-1,1)', '0')),
 ],
 'reverse-integer': [
  E('Trailing zeros', '120 → 21', 'Leading zeros of the result just disappear: 0, 2, 21.',
    ('new C().reverse(120)', '21')),
  E('Reversed value overflows', '1534236469 → 0', '9646324351 is too big: check res against MAX / 10 before multiplying.',
    ('new C().reverse(1534236469)', '0')),
  E('Integer.MIN_VALUE', '-2147483648 → 0', 'Math.abs can\'t make it positive; % keeps the sign, so pop negative digits.',
    ('new C().reverse(-2147483648)', '0')),
 ],
})
