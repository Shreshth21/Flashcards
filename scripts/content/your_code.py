"""Shreshth's own Java, transcribed from his notes (Dsa.pdf), applied over the batch scripts by lib.P.

YOURS[slug][approach name] = dict(java=..., fixes=[...])
  java   – his code, verbatim apart from removing the `class Solution {}` wrapper
           (and adding the LeetCode method signature where a handwritten snippet had none).
  fixes  – plain-English notes for every change needed to compile or give the right answer.
Approaches from the notes that are not listed here only describe the idea, so they keep Claude's code.
"""

YOURS = {
 'k-closest-points-to-origin': {
  'Max-heap of size k': dict(java='''
public int[][] kClosest(int[][] points, int k) {
    PriorityQueue<int[]> pq = new PriorityQueue<>((a, b) -> Integer.compare(dist(b), dist(a)));
    for (int[] i : points) {
        pq.add(i);
        if (pq.size() > k) pq.poll();
    }
    return pq.toArray(new int[k][]);
}

public int dist(int[] x) {
    return x[0] * x[0] + x[1] * x[1];
}'''),
 },
 'kth-largest-element-in-a-stream': {
  'Min-heap of size k': dict(java='''
class KthLargest {
    PriorityQueue<Integer> pq;
    int k;

    public KthLargest(int k, int[] nums) {
        pq = new PriorityQueue<Integer>();
        this.k = k;
        for(int i: nums) add(i);
    }

    public int add(int val) {
        pq.offer(val);
        while(pq.size() > k) pq.poll();
        return pq.peek();
    }
}''', fixes=['The constructor calls add(i) instead of pq.offer(i), so the heap is trimmed while adding and stays at size k.']),
 },
 'last-stone-weight': {
  'Max-heap': dict(java='''
public int lastStoneWeight(int[] stones) {
    PriorityQueue<Integer> pq = new PriorityQueue<>(Collections.reverseOrder());
    for(int i: stones) pq.offer(i);

    while(pq.size() > 1){
        int x = pq.poll();
        int y = pq.poll();
        pq.offer(x-y);
    }

    return pq.poll();
}'''),
 },
 'implement-trie-prefix-tree': {
  'Trie nodes with child arrays': dict(java='''
class Trie {

    //inner class
    private static class TrieNode {
        TrieNode[] children;
        boolean isLeaf;

        public TrieNode() {
            children  = new TrieNode[26];
            isLeaf = false;
        }

        public boolean containsKey(char x){
            return children[x - 'a'] != null;
        }

        public TrieNode get(char x){
            return children[x - 'a'];
        }

        public void put(char x){
            children[x - 'a'] = new TrieNode();
        }
    }

    //root node
    private final TrieNode root;

    //initialise root node from constructor
    public Trie(){
        root = new TrieNode();
    }

    public void insert(String word) {
        TrieNode curr = root;
        int n = word.length();
        for(int i=0; i<n; i++){
            char x = word.charAt(i);
            if(!curr.containsKey(x)) curr.put(x);
            curr = curr.get(x);
        }
        curr.isLeaf = true;
    }

    public boolean search(String word) {
        TrieNode curr = root;
        int n = word.length();
        for(int i=0; i<n; i++){
            char x = word.charAt(i);
            if(!curr.containsKey(x)) return false;
            curr = curr.get(x);
        }
        return curr.isLeaf;
    }

    public boolean startsWith(String prefix) {
        TrieNode curr = root;
        int n = prefix.length();
        for(int i=0; i<n; i++){
            char x = prefix.charAt(i);
            if(!curr.containsKey(x)) return false;
            curr = curr.get(x);
        }
        return true;
    }
}'''),
 },
 'construct-binary-tree-from-preorder-and-inorder-traversal': {
  'Index map + preorder pointer': dict(java='''
Integer preIndex = 0;
HashMap<Integer, Integer> map = new HashMap<>();

public TreeNode buildTree(int[] preorder, int[] inorder) {

    int n = inorder.length;

    for(int i=0; i<n; i++){
        map.put(inorder[i], i);
    }

    return recursive(preorder, 0, n-1);
}

public TreeNode recursive(int[] preorder, int low, int high){

    if(low > high) return null;

    int currValue = preorder[preIndex++];
    TreeNode nn = new TreeNode(currValue);
    int idx = map.get(currValue);

    nn.left = recursive(preorder, low, idx-1);
    nn.right = recursive(preorder, idx+1, high);

    return nn;

}'''),
 },
 'kth-smallest-element-in-a-bst': {
  'Recursive in-order with a counter': dict(java='''
int res = -1;
int count = 0;
public int kthSmallest(TreeNode root, int k) {
    count = k;
    dfs(root);
    return res;
}

public void dfs(TreeNode root){
    if(root == null || count <= 0) return;

    dfs(root.left);
    count--;
    if(count == 0) res = root.val;
    dfs(root.right);
}''', fixes=['Added || count <= 0 to stop once the answer is found: O(h + k) instead of visiting every node.']),
 },
 'contains-duplicate': {
  'HashSet': dict(java='''
public boolean containsDuplicate(int[] nums) {
    HashSet<Integer> set = new HashSet<>();
    for(int i : nums){
        if(set.contains(i)){
            return true;
        }
        set.add(i);
    }
    return false;
}'''),
 },
 'valid-anagram': {
  'Sorting': dict(java='''
public boolean isAnagram(String s, String t) {
    if(s.length() != t.length()) return false;

    List<Character> sortedS = s
    .chars()
    .mapToObj(c -> (char)c)
    .sorted()
    .collect(Collectors.toList());

    List<Character> sortedT = t
    .chars()
    .mapToObj(c -> (char)c)
    .sorted()
    .collect(Collectors.toList());

    int n = s.length();
    for(int i=0; i<n; i++){
        if(!sortedS.get(i).equals(sortedT.get(i))) return false;
    }

    return true;
}'''),
  'Frequency array': dict(java='''
public boolean isAnagram(String s, String t) {
    if (s.length() != t.length()) return false;
    int[] count = new int[26];
    for (int i=0; i<s.length(); i++){
        count[s.charAt(i) - 'a']++;
        count[t.charAt(i) - 'a']--;
    }
    for (int val : count){
        if (val != 0) return false;
    }
    return true;
}''', fixes=['Added the length check at the top: without it, t.charAt(i) can run past the end of t (or a longer t is never fully counted).']),
  'HashMap of counts': dict(java='''
public boolean isAnagram(String s, String t) {
    if (s.length() != t.length()) return false;
    HashMap<Character, Integer> map = new HashMap<>();
    for (char x : s.toCharArray()){
        map.put(x, map.getOrDefault(x, 0) + 1);
    }
    for (char x : t.toCharArray()){
        if (!map.containsKey(x) || map.get(x) == 0)
        { return false; }
        map.put(x, map.get(x) - 1);
    }
    return true;
}''', fixes=['Your notes describe building the frequency map from s in words; the loop that does it is written out here.', 'Added the length check, so a t with extra characters is not accepted.']),
 },
 'two-sum': {
  'One-pass HashMap': dict(java='''
public int[] twoSum(int[] nums, int target) {
    HashMap<Integer, Integer> map = new HashMap<>();

    int[] res = new int[2];

    int n = nums.length;
    for (int i=0; i<n; i++){
        if(map.containsKey(nums[i])){
            res[0] = i;
            res[1] = map.get(nums[i]);
            return res;
        }
        map.put(target - nums[i], i);
    }

    return res;
}'''),
 },
 'group-anagrams': {
  'Sorted string as key': dict(java='''
public List<List<String>> groupAnagrams(String[] strs) {

    HashMap<String, List<String>> map = new HashMap<>();
    int n = strs.length;

    for(String i : strs){
        String sorted = sortString(i);
        if(map.containsKey(sorted)){
            map.get(sorted).add(i);
        }else{
            map.put(sorted, new ArrayList<>(Arrays.asList(i)));
        }
    }

    return new ArrayList<>(map.values());
}

public String sortString(String str){
    char[] charArray = str.toCharArray();
    Arrays.sort(charArray);
    return new String(charArray);
}'''),
 },
 'top-k-frequent-elements': {
  'Sort by frequency': dict(java='''
public int[] topKFrequent(int[] nums, int k) {

    HashMap<Integer, Integer> map = new HashMap<>();
    int[] res = new int[k];

    for(int i: nums){
        if(map.containsKey(i)){
            map.put(i, map.get(i)+1);
        }else{
            map.put(i, 1);
        }
    }

    List<Map.Entry<Integer, Integer>> list = new ArrayList<>(map.entrySet());
    Collections.sort(list, new Comparator<Map.Entry<Integer, Integer>>() {
        public int compare(Map.Entry<Integer, Integer> o1, Map.Entry<Integer, Integer> o2){
            return o2.getValue() - o1.getValue();
        }
    });


    int i=0;

    HashMap<Integer, Integer> sortedMap = new LinkedHashMap<>();
    for(Map.Entry<Integer, Integer> entry: list){
        sortedMap.put(entry.getKey(), entry.getValue());
        if(i<k){
            res[i] = entry.getKey();
        }
        i++;
    }

    return res;
}'''),
  'Bucket sort': dict(java='''
public int[] topKFrequent(int[] nums, int k) {

    int[] res = new int[k];
    HashMap<Integer, Integer> map = new HashMap<>();
    int n = nums.length;

    for(int i: nums){
        if(map.containsKey(i)){
            map.put(i, map.get(i)+1);
        }else{
            map.put(i, 1);
        }
    }

    List<List<Integer>> buckets = new ArrayList<>();
    for(int i=0; i<n+1; i++){
        buckets.add(new ArrayList<Integer>());
    }

    for(int key: map.keySet()){
        int frequency = map.get(key);
        buckets.get(frequency).add(key);
    }

    int count = 0;
    for(int i=n; i>0; i--){
        List<Integer> l = buckets.get(i);
        for(int j: l){
            if(count < k){
                res[count++] = j;
            }

        }
    }

    return res;


}'''),
 },
 'product-of-array-except-self': {
  'Prefix and suffix arrays': dict(java='''
public int[] productExceptSelf(int[] nums) {
    List<Integer> productFromLeft = new ArrayList<>();
    List<Integer> productFromRight = new ArrayList<>();

    int n = nums.length;
    productFromLeft.add(1);
    productFromRight.add(1);

    int product = 1;
    for(int i=1; i<n; i++){
        product *= nums[i-1];
        productFromLeft.add(product);
    }

    product = 1;
    for(int i=n-2; i>=0; i--){
        product *= nums[i+1];
        productFromRight.add(0, product);
    }

    int[] res = new int[n];
    for(int i=0; i<n; i++){
        res[i] = productFromLeft.get(i)*productFromRight.get(i);
    }

    return res;

}'''),
  'Prefix in output, suffix on the fly': dict(java='''
public int[] productExceptSelf(int[] nums) {
    int n = nums.length;

    int[] res = new int[n];
    Arrays.fill(res,1);

    int prod = 1;
    for(int i=1; i<n; i++){
        prod *= nums[i-1];
        res[i] *= prod;
    }

    prod = 1;
    for(int i=n-2; i>=0; i--){
        prod *= nums[i+1];
        res[i] *= prod;
    }

    return res;
}'''),
 },
 'valid-sudoku': {
  'Sets for rows, columns and boxes': dict(java='''
public boolean isValidSudoku(char[][] board) {
    List<HashSet<Character>> setBox = new ArrayList<>();
    for (int i = 0; i < 9; i++) {
        setBox.add(new HashSet<>());
    }

    for (int i = 0; i < 9; i++) {
        HashSet<Character> setRow = new HashSet<>();
        HashSet<Character> setCol = new HashSet<>();

        for (int j = 0; j < 9; j++) {
            // Row Check (Current cell)
            char x = board[i][j];
            if (x != '.') {
                if (!setRow.add(x)) return false; // .add() returns false if item exists

                // Box Check (Current cell)
                int boxIndex = (i / 3) * 3 + (j / 3);
                if (!setBox.get(boxIndex).add(x)) return false;
            }

            // Column Check (Transposed cell)
            char y = board[j][i];
            if (y != '.') {
                if (!setCol.add(y)) return false;
            }
        }
    }
    return true;
}'''),
 },
 'encode-and-decode-strings': {
  'Length + # prefix': dict(java='''
public String encode(List<String> arr) {

    int n = arr.size();
    StringBuilder res = new StringBuilder();
    for(int i=0; i<n; i++){
        String x = arr.get(i);
        res = res.append(x.length()).append("#").append(x);
    }
    return res.toString();
}

public ArrayList<String> decode(String s) {

    ArrayList<String> res = new ArrayList<>();
    int n = s.length();

    int i=0;
    int j=0;
    while(i<n){
        while(j<n && s.charAt(j)!='#'){
            j++;
        }

        int len = Integer.parseInt(s.substring(i, j));
        String temp = s.substring(j+1, j+len+1);
        res.add(temp);
        i = j+len+1;
        j = i;
    }

    return res;
}''', fixes=['encode takes List<String> (LeetCode 271 / NeetCode signature) instead of String arr[]: arr.length → arr.size(), arr[i] → arr.get(i). The logic is unchanged.']),
 },
 'longest-consecutive-sequence': {
  'HashSet, count from sequence starts': dict(java='''
public int longestConsecutive(int[] nums) {
    HashSet<Integer> set = new HashSet<>();
    int res = 0;

    for(int i: nums){
        set.add(i);
    }

    int count = 1;
    for(int i: set){
        count = 1;
        if(!set.contains(i-1)){
            while(set.contains(i+1)){
                i++;
                count++;
            }
            res = Math.max(count, res);
        }
    }

    return res;
}'''),
 },
 'valid-palindrome': {
  'Two pointers': dict(java='''
public boolean isPalindrome(String s) {

    int n = s.length();
    int first = 0;
    int last = n-1;

    while(first<last){
        while(first<n && !Character.isLetterOrDigit(s.charAt(first)))
        {
            first++;
        }

        while(last>=0 && !Character.isLetterOrDigit(s.charAt(last))){
            last--;
        }

        if(first < n
           && last >= 0
           && Character.toLowerCase(s.charAt(first))
              != Character.toLowerCase(s.charAt(last))){
            return false;
        }
        else{
            first++;
            last--;
        }

    }

    return true;
}'''),
 },
 'two-sum-ii-input-array-is-sorted': {
  'Two pointers': dict(java='''
public int[] twoSum(int[] nums, int target) {

    int n = nums.length;
    int first = 0;
    int last = n-1;
    int[] res = new int[2];

    while(first < last){
        int sum = nums[first] + nums[last];

        if(sum > target){
            last--;
        }
        if(sum < target){
            first++;
        }
        if(sum == target){
            res[0] = first+1;
            res[1] = last+1;
            break;
        }
    }

    return res;
}'''),
 },
 '3sum': {
  'Sort + fixed pointer + two pointers': dict(java='''
public List<List<Integer>> threeSum(int[] nums) {
    int n = nums.length;
    Arrays.sort(nums);
    List<List<Integer>> res = new ArrayList<>();

    for(int i=0; i<n-2; i++){
        if(i>0 && nums[i]==nums[i-1]){
                continue;
        }

        int low = i+1;
        int high = n-1;

        while(low<high){
            int sum = nums[high] + nums[low] + nums[i];
            if(sum == 0 ){
                List<Integer> temp = Arrays.asList(nums[i], nums[low], nums[high]);
                res.add(temp);

                while(low<high && nums[low]==nums[low+1]){
                    low++;
                }
                while(low<high && nums[high]==nums[high-1]){
                    high--;
                }

                high--;
                low++;
            }
            if(sum > 0){
                high--;
            }
            if(sum < 0){
                low++;
            }
        }
    }
    return res;
}'''),
 },
 'container-with-most-water': {
  'Two pointers, skip shorter lines': dict(java='''
public int maxArea(int[] height) {

    int n = height.length;
    int low = 0;
    int high = n-1;
    int maxArea = 0;

    while(low<high){
        int h = Math.min(height[low], height[high]);
        int area = h * (high-low);
        maxArea = Math.max(area, maxArea);

        while(low<high && height[low]<=h){
            low++;
        }
        while(low<high && height[high]<=h){
            high--;
        }
    }

    return maxArea;
}'''),
 },
 'trapping-rain-water': {
  'Prefix and suffix max arrays': dict(java='''
public int trap(int[] height) {

    int n = height.length;
    int[] maxPrefix = new int[n];
    int[] maxSuffix = new int[n];

    int max = height[0];
    for(int i=1; i<n; i++){
        max = Math.max(max, height[i]);
        maxPrefix[i] = max;
    }

    max = height[n-1];
    for(int i=n-2; i>=0; i--){
        max = Math.max(max, height[i]);
        maxSuffix[i] = max;
    }

    int res = 0;
    for(int i=1; i<n-1; i++){
        int water = Math.min(maxPrefix[i], maxSuffix[i]) - height[i];
        if(water>0){
            res += water;
        }
    }

    return res;
}'''),
  'Two pointers': dict(java='''
public int trap(int[] height) {
    int n = height.length;
    if (n <= 2) return 0;

    int leftMax = height[0];
    int rightMax = height[n-1];
    int left = 1;
    int right = n-2;
    int res = 0;

    while (left <= right) {
        if (leftMax <= rightMax) {
            leftMax = Math.max(leftMax, height[left]);
            res += leftMax - height[left];
            left++;
        } else {
            rightMax = Math.max(rightMax, height[right]);
            res += rightMax - height[right];
            right--;
        }
    }

    return res;
}'''),
 },
 'best-time-to-buy-and-sell-stock': {
  'Two pointers (buy, sell)': dict(java='''
public int maxProfit(int[] prices) {
    int n = prices.length;
    int buy = 0;
    int sell = 1;
    int maxProfit = 0;

    while(sell<n){
        if(prices[sell] >= prices[buy]){
            int profit = prices[sell] - prices[buy];
            maxProfit = Math.max(maxProfit, profit);
            sell++;
        }else{
            buy = sell;
        }
    }

    return maxProfit;
}'''),
  'One pass, min so far': dict(java='''
public int maxProfit(int[] prices) {

    int maxProfit = 0;
    int minPriceYet = prices[0];
    int n = prices.length;

    for(int i=1; i<n; i++){
        int profit = prices[i] - minPriceYet;
        maxProfit = Math.max(profit, maxProfit);
        minPriceYet = Math.min(prices[i], minPriceYet);
    }

    return maxProfit;
}'''),
 },
 'longest-substring-without-repeating-characters': {
  'Sliding window with last-index map': dict(java='''
public int lengthOfLongestSubstring(String s) {
    int n = s.length();
    int left = 0;
    int res = 0;
    HashMap<Character, Integer> map = new HashMap<>();

    for(int right=0; right<n; right++){

        char currentChar = s.charAt(right);
        if(map.containsKey(currentChar) && map.get(currentChar) >= left){
            left = map.get(currentChar)+1;
        }
        map.put(currentChar, right);
        res = Math.max(res, right-left+1);

    }

    return res;
}'''),
 },
 'longest-repeating-character-replacement': {
  'Sliding window (never shrinks)': dict(java='''
public int characterReplacement(String s, int k) {
    int[] freqMap = new int[26];
    int maxFreq = 0;
    int res = 0;
    int n = s.length();
    int l = 0;

    for(int r = 0; r<n; r++){

        char curr = s.charAt(r);
        freqMap[curr - 'A']++;
        maxFreq = Math.max(maxFreq, freqMap[curr-'A']);

        if((r-l+1) - maxFreq > k){
            freqMap[s.charAt(l) - 'A']--;
            l++;
        }

        res = Math.max(res, (r-l+1));

    }

    return res;
}'''),
 },
 'permutation-in-string': {
  'Two count arrays + matches': dict(java='''
public boolean checkInclusion(String s1, String s2) {
    int n = s2.length();
    int windowSize = s1.length();

    if(windowSize > n) return false;

    int[] s1Map = new int[26];
    int[] s2Map = new int[26];

    int low = 0;
    int high = windowSize-1;

    int matches = 0;

    for(int i=0; i<windowSize; i++){
        s1Map[s1.charAt(i) - 'a']++;
        s2Map[s2.charAt(i) - 'a']++;
    }

    for(int i=0; i<26; i++){
        if(s1Map[i]==s2Map[i]){
            matches++;
        }
    }

    while(high < n){
        if(matches == 26){
            return true;
        }

        if(high == n-1) break;

        int lowIndx = s2.charAt(low) - 'a';
        int highIndx = s2.charAt(high+1) - 'a';

        if(s1Map[lowIndx] == s2Map[lowIndx]) matches--;
        s2Map[lowIndx]--;
        if(s1Map[lowIndx] == s2Map[lowIndx]) matches++;

        if(s1Map[highIndx] == s2Map[highIndx]) matches--;
        s2Map[highIndx]++;
        if(s1Map[highIndx] == s2Map[highIndx]) matches++;

        low++;
        high++;
    }

    return false;
}'''),
  'One count array with a guard': dict(java='''
public boolean checkInclusion(String s1, String s2) {

    int len1 = s1.length();
    int len2 = s2.length();

    int[] map = new int[26];

    int left = 0;

    for(int i=0; i<len1; i++){
        map[s1.charAt(i) - 'a']++;
    }

    for(int right=0; right<len2; right++){
        int rChar = s2.charAt(right) - 'a';
        map[rChar]--;

        while(map[rChar] < 0){
            map[s2.charAt(left) - 'a']++;
            left++;
        }

        if(right-left+1 == len1){
            return true;
        }
    }

    return false;
}'''),
 },
 'minimum-window-substring': {
  'Sliding window with have / need': dict(java='''
public String minWindow(String s, String t) {

    if(s.length() < t.length()) return "";

    int[] tMap = new int[128];
    int[] windowMap = new int[128];

    int need = 0;
    for(char x: t.toCharArray()){
        if(tMap[x] == 0) need++;
        tMap[x]++;
    }

    int have = 0;
    int minLen = Integer.MAX_VALUE;
    int minLeft = 0;

    int left = 0;

    for(int right = 0; right<s.length(); right++){

        char rChar = s.charAt(right);
        windowMap[rChar]++;

        if(tMap[rChar] > 0 && tMap[rChar] == windowMap[rChar]) have++;

        while(have == need){

            if((right-left+1) < minLen){
                minLeft = left;
                minLen = right-left+1;
            }

            char lChar = s.charAt(left);
            windowMap[lChar]--;
            if(tMap[lChar]>0 && windowMap[lChar]<tMap[lChar]) have--;
            left++;

        }
    }

    return minLen == Integer.MAX_VALUE ? "" : s.substring(minLeft, minLeft+minLen);
}'''),
 },
 'sliding-window-maximum': {
  'Monotonic deque': dict(java='''
public int[] maxSlidingWindow(int[] nums, int k) {
    int n = nums.length;
    Deque<Integer> queue = new ArrayDeque<>();
    int[] res = new int[n-k+1];

    for(int i=0; i<n; i++){

        while(!queue.isEmpty() && nums[i] > nums[queue.peekLast()]){
            queue.pollLast();
        }

        queue.offerLast(i);

        while(queue.peekFirst() <= i-k){
            queue.pollFirst();
        }

        if(i >= k-1){
            res[i-k+1] = nums[queue.peekFirst()];
        }
    }

    return res;
}'''),
 },
 'valid-parentheses': {
  'Stack': dict(java='''
public boolean isValid(String s) {

    Stack<Character> stack = new Stack<>();

    for(char x: s.toCharArray()){
        if(x=='(' || x=='{' || x=='['){
            stack.push(x);
        }

        else if(!stack.isEmpty() && x==')' && stack.peek()=='(') stack.pop();

        else if(!stack.isEmpty() && x=='}' && stack.peek()=='{') stack.pop();

        else if(!stack.isEmpty() && x==']' && stack.peek()=='[') stack.pop();

        else return false;

    }

    return stack.isEmpty() ? true : false;

}'''),
 },
 'min-stack': {
  'One stack, store previous min in pairs': dict(java='''
class MinStack {

    Stack<Integer> st = new Stack<>();
    int min = Integer.MAX_VALUE;

    public MinStack() {

    }

    public void push(int val) {
        if(val<=min){
            st.push(min);
            min = val;
        }
        st.push(val);
    }

    public void pop() {
        if(st.pop()==min) min = st.pop();
    }

    public int top() {
        return st.peek();
    }

    public int getMin() {
        return min;
    }
}'''),
 },
 'evaluate-reverse-polish-notation': {
  'Stack': dict(java='''
public int evalRPN(String[] tokens) {

    Stack<Integer> st = new Stack<>();

    for(String x: tokens){

        if(x.equals("+")){
            int a = st.pop();
            int b = st.pop();
            st.push(b+a);
        }
        else if(x.equals("-")){
            int a = st.pop();
            int b = st.pop();
            st.push(b-a);
        }
        else if(x.equals("/")){
            int a = st.pop();
            int b = st.pop();
            st.push(b/a);
        }
        else if(x.equals("*")){
            int a = st.pop();
            int b = st.pop();
            st.push(b*a);
        }
        else{
            st.push((Integer.parseInt(x)));
        }
    }

    return !st.isEmpty() ? st.peek() : -1;

}'''),
 },
 'generate-parentheses': {
  'Backtracking with open/close counts': dict(java='''
public List<String> generateParenthesis(int n) {

    ArrayList<String> res = new ArrayList<>();
    backTrack(res, 0, 0, "", n);
    return res;

}

public void backTrack(ArrayList<String> res, int open, int close, String current, int n){

    if(open==n && close==n){
        res.add(current);
        return;
    }

    if(open < n){
        backTrack(res, open+1, close, current+"(", n);
    }

    if(close < open){
        backTrack(res, open, close+1, current+")", n);
    }

}'''),
 },
 'daily-temperatures': {
  'Monotonic decreasing stack': dict(java='''
public int[] dailyTemperatures(int[] temp) {
    Stack<Integer> st = new Stack<>();
    int n = temp.length;
    int[] res = new int[n];

    for(int i=0; i<n; i++){
        while(!st.isEmpty() && temp[st.peek()] < temp[i]){
            int idx = st.pop();
            res[idx] = i-idx;
        }
        st.push(i);
    }

    return res;
}'''),
 },
 'car-fleet': {
  'Sort + running fleet time': dict(java='''
public int carFleet(int target, int[] position, int[] speed) {

    int n = speed.length;

    // 1. Create an array of indices [0, 1, 2, 3, 4]
    Integer[] indices = new Integer[n];
    for (int i = 0; i < n; i++) indices[i] = i;

    // 2. Sort indices based on the values in the position array
    Arrays.sort(indices, Comparator.comparingInt(i -> position[i]));

    // 3. Rebuild the arrays using the sorted indices
    int[] sortedPos = new int[n];
    int[] sortedSpeed = new int[n];
    double[] time = new double[n];

    for (int i = 0; i < n; i++) {
        sortedPos[i] = position[indices[i]];
        sortedSpeed[i] = speed[indices[i]];
        time[i] = (double)(target-sortedPos[i])/sortedSpeed[i];
    }

    int res = 0;
    double currFleetTime = 0;

    for(int i=n-1; i>=0; i--){
        if(time[i] > currFleetTime){
            currFleetTime = time[i];
            res++;
        }
    }

    return res;
}'''),
  'Counting sort by position': dict(java='''
public int carFleet(int target, int[] position, int[] speed) {

    double[] arrivalTimes = new double[target+1];
    int n = position.length;

    for(int i=0; i<n; i++){
        arrivalTimes[position[i]] = (double)(target - position[i])/speed[i];
    }

    int res = 0;
    double currFleetTime = 0;

    for(int i=target; i>=0; i--){
        if(arrivalTimes[i] > 0 && arrivalTimes[i]>currFleetTime){
            res++;
            currFleetTime = arrivalTimes[i];
        }
    }

    return res;
}'''),
 },
 'largest-rectangle-in-histogram': {
  'Previous/next smaller arrays': dict(java='''
public int largestRectangleArea(int[] heights) {
    int n = heights.length;
    int[] leftPrefix = new int[n];
    int[] rightPrefix = new int[n];

    Stack<Integer> st = new Stack<>();

    for(int i=0; i<n; i++){
        while(!st.isEmpty() && st.peek()!= -1 && heights[st.peek()] >= heights[i]){
            st.pop();
        }
        leftPrefix[i] = st.isEmpty() ? 0 : st.peek()+1;
        st.push(i);
    }

    st.clear();

    for(int i=n-1; i>=0; i--){
        while(!st.isEmpty() && st.peek()!= -1 && heights[st.peek()] >= heights[i]){
            st.pop();
        }
        rightPrefix[i] = st.isEmpty() ? n-1 : st.peek()-1;
        st.push(i);
    }

    int res = 0;
    for(int i=0; i<n; i++){
        int area = (rightPrefix[i] - leftPrefix[i] + 1) * heights[i];
        res = Math.max(res, area);
    }

    return res;
}'''),
  'Single-pass monotonic stack': dict(java='''
public int largestRectangleArea(int[] heights) {

    int n = heights.length;
    Stack<Integer> st = new Stack<>();
    int res = 0;

    for(int i=0; i<n; i++){
        while(!st.isEmpty() && heights[i]<=heights[st.peek()]){
            int nse = i; //next smaller element
            int curr = st.pop();
            int pse = st.isEmpty() ? -1 : st.peek(); //prev smaller element
            int area = (nse-pse-1)*heights[curr];
            res = Math.max(res, area);
        }
        st.push(i);
    }

    while(!st.isEmpty()){
        int nse = n;
        int curr = st.pop();
        int pse = st.isEmpty() ? -1 : st.peek();
        int area = (nse-pse-1)*heights[curr];
        res = Math.max(res, area);
    }

    return res;

}'''),
 },
 'binary-search': {
  'Binary search': dict(java='''
public int search(int[] nums, int target) {
    int n = nums.length;
    int low = 0;
    int high = n-1;

    while(low <= high){
        int mid = low + (high-low)/2;

        if(nums[mid] == target){
            return mid;
        }
        else if(nums[mid] < target){
            low = mid+1;
        }
        else{
            high = mid-1;
        }
    }

    return -1;
}'''),
 },
 'search-a-2d-matrix': {
  'Binary search twice': dict(java='''
public boolean searchMatrix(int[][] matrix, int target) {
    int n = matrix.length;
    int m = matrix[0].length;

    int low = 0;
    int high = n-1;
    int colMid = 0;
    while(low<=high){
        colMid = low + (high-low)/2;
        if(matrix[colMid][0] == target) return true;
        else if(matrix[colMid][0] > target) high = colMid-1;
        else{
            if(matrix[colMid][0] < target && matrix[colMid][m-1] >= target) break;
            low = colMid+1;
        }
    }

    low = 0;
    high = m-1;
    while(low<=high){
        int mid = low + (high-low)/2;
        if(matrix[colMid][mid] == target) return true;
        else if(matrix[colMid][mid] > target) high = mid-1;
        else low = mid+1;
    }

    return false;
}'''),
  'Flattened binary search': dict(java='''
public boolean searchMatrix(int[][] matrix, int target) {
    int n = matrix.length;
    int m = matrix[0].length;

    int low = 0;
    int high = (n*m) - 1;

    while(low <= high){
        int mid = low + (high-low)/2;
        int row = mid/m;
        int col = mid%m;

        if(matrix[row][col] == target) return true;
        else if(matrix[row][col] < target) low = mid+1;
        else high = mid-1;
    }

    return false;
}'''),
 },
 'koko-eating-bananas': {
  'Binary search on speed': dict(java='''
public int minEatingSpeed(int[] piles, int h) {

    int low = 1;
    int high = 0;
    for(int x: piles) high = Math.max(x, high);

    while(low<=high){
        int mid = low + (high-low)/2;
        long hours = calcHours(piles, mid);

        if(hours <= h) high = mid-1;
        else low = mid+1;
    }

    return low;
}

public long calcHours(int[] piles, int speed){
    // made it long intentionally for very long pile inputs so that hours dont turn negative
    long hours = 0;
    for(int x: piles){
        // pure integer ceiling division trick: (x + y - 1) / y
        // eg: 5/3 = (5+3-1)/3 = 7/3 = 2
        hours += (x + speed - 1)/speed;
    }
    return hours;
}'''),
 },
 'search-in-rotated-sorted-array': {
  'Binary search on the sorted half': dict(java='''
public int search(int[] nums, int target) {
    int n = nums.length;
    int low = 0;
    int high  = n-1;

    while(low <= high){
        int mid = low + (high - low)/2;

        if(nums[mid] == target){
            return mid;
        }

        //first half is sorted
        if(nums[low] <= nums[mid]){
            //within the sorted half
            if(nums[low] <= target && target <= nums[mid]){
                high = mid-1;
            }
            //not in sorted half
            else{
                low = mid+1;
            }
        }

        //second half is sorted
        else{
            //within the sorted half
            if(nums[mid] <= target && target <= nums[high]){
                low = mid+1;
            }
            //not in sorted half
            else{
                high = mid-1;
            }
        }
    }

    return -1;
}'''),
 },
 'find-minimum-in-rotated-sorted-array': {
  'Binary search on the sorted half': dict(java='''
public int findMin(int[] nums) {
    int n = nums.length;
    int low = 0;
    int high = n-1;
    int min = nums[0];

    while(low <= high){
        int mid = low + (high-low)/2;

        //first half sorted
        if(nums[low] <= nums[mid]){
            min = Math.min(nums[low], min);
            low = mid+1;
        }

        //second half sorted
        else{
            min = Math.min(nums[mid], min);
            high = mid-1;
        }
    }

    return min;
}'''),
 },
 'time-based-key-value-store': {
  'Map + binary search for the floor': dict(java='''
class Data {
    String value;
    Integer time;

    public Data(String value, Integer time){
        this.value = value;
        this.time = time;
    }
}

class TimeMap {

    HashMap<String, List<Data>> map;

    public TimeMap() {
        map = new HashMap<>();
    }

    public void set(String key, String value, int timestamp) {
        if(!map.containsKey(key)){
            map.put(key, new ArrayList<Data>());
        }
        map.get(key).add(new Data(value, timestamp));
    }

    public String get(String key, int timestamp) {
        List<Data> arr = map.get(key);
        if(arr == null) return "";
        return binarySearch(arr, timestamp);
    }

    public String binarySearch(List<Data> arr, int time) {
        int low = 0;
        int high = arr.size() - 1;
        String res = "";

        while (low <= high) {
            int mid = low + (high - low) / 2;

            if (arr.get(mid).time == time) {
                return arr.get(mid).value; // Exact match found
            } else if (arr.get(mid).time < time) {
                res = arr.get(mid).value;  // This is a valid floor candidate
                low = mid + 1; // Try to find a larger valid timestamp
            } else {
                high = mid - 1; // Too big, search left
            }
        }
        return res;
    }

}'''),
 },
 'reverse-linked-list': {
  'Iterative, three pointers': dict(java='''
public ListNode reverseList(ListNode head) {

    ListNode prev = null;
    ListNode curr = head;

    while(curr!=null){
        ListNode ahead = curr.next;
        curr.next = prev;
        prev = curr;
        curr = ahead;
    }

    return prev;
}'''),
 },
 'merge-two-sorted-lists': {
  'Dummy node + tail': dict(java='''
public ListNode mergeTwoLists(ListNode list1, ListNode list2) {

    ListNode dummy = new ListNode(-1);
    ListNode tail = dummy;

    while(list1 != null && list2 != null){
        if(list1.val <= list2.val){
            tail.next = list1;
            list1 = list1.next;
        }
        else{
            tail.next = list2;
            list2 = list2.next;
        }

        tail = tail.next;
    }

    if(list1 != null){
        tail.next = list1;
    }
    if(list2 != null){
        tail.next = list2;
    }

    return dummy.next;
}'''),
 },
 'reorder-list': {
  'Index map': dict(java='''
public void reorderList(ListNode head) {

    int n = 0;
    HashMap<Integer, ListNode> map = new HashMap<>();
    ListNode pointer = head;

    while(pointer != null){
        map.put(n, pointer);
        pointer = pointer.next;
        n++;
    }

    int left = 0;
    int right = n-1;

    while(left < right){
        ListNode l = map.get(left);
        ListNode r = map.get(right);

        r.next = l.next;
        l.next = r;

        left++;
        right--;
    }

    ListNode l = map.get(left);
    l.next = null;

}'''),
  'Middle, reverse, merge': dict(java='''
public void reorderList(ListNode head) {

    if (head == null || head.next == null) return;

    // 1. find middle
    ListNode slow = head;
    ListNode fast = head;
    while(fast!=null && fast.next != null){
        slow = slow.next;
        fast = fast.next.next;
    }

    // 2. reverse 2nd half
    ListNode prev = null;
    ListNode curr = slow.next;
    slow.next = null;
    while(curr != null){
        ListNode ahead = curr.next;
        curr.next = prev;
        prev = curr;
        curr = ahead;
    }

    // 3. merge the 2 lists
    ListNode first = head;
    ListNode second = prev;
    // 2nd list will always be equal or shorter
    while(second != null){
        ListNode fNext = first.next;
        ListNode sNext = second.next;

        first.next = second;
        second.next = fNext;

        first = fNext;
        second = sNext;
    }
}'''),
 },
 'remove-nth-node-from-end-of-list': {
  'One pass with a gap': dict(java='''
public ListNode removeNthFromEnd(ListNode head, int n) {
    ListNode dummy = new ListNode(-1, head);
    ListNode first = dummy;
    ListNode second = dummy;

    for(int i=0; i<=n; i++){
        first = first.next;
    }

    while(first != null){
        first = first.next;
        second = second.next;
    }

    second.next = second.next.next;
    return dummy.next;

}'''),
 },
 'copy-list-with-random-pointer': {
  'Interweave copies': dict(java='''
public Node copyRandomList(Node head) {

    if(head == null) return head;

    // Phase 1: Interweave
    Node itr = head;
    while(itr != null){
        Node nn = new Node(itr.val);
        nn.next = itr.next;
        itr.next = nn;
        itr = nn.next;
    }

    // Phase 2: Copy random pointers
    itr = head;
    while(itr != null){
        if(itr.random != null){
            itr.next.random = itr.random.next;
        }
        itr = itr.next.next;
    }

    // Phase 3: Split the lists
    itr = head;
    Node res = head.next;
    Node deepCopy = head.next;
    while(itr != null){
        itr.next = itr.next.next;
        if(deepCopy.next != null) {
            deepCopy.next = deepCopy.next.next;
        }
        itr = itr.next;
        deepCopy = deepCopy.next;
    }

    return res;
}'''),
 },
 'add-two-numbers': {
  'Convert with BigInteger': dict(java='''
public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
    // 1. Convert both linked lists to their reversed string representations
    String numStr1 = getReversedNumberString(l1);
    String numStr2 = getReversedNumberString(l2);

    // 2. Parse strings into BigInteger to prevent overflow
    BigInteger b1 = new BigInteger(numStr1);
    BigInteger b2 = new BigInteger(numStr2);

    // 3. Add the two BigIntegers
    BigInteger sum = b1.add(b2);

    // 4. Convert the sum back to a string and reverse it
    String sumStr = sum.toString();
    String reversedSumStr = new StringBuilder(sumStr).reverse().toString();

    // 5. Build the output linked list from the reversed string
    ListNode dummy = new ListNode(0);
    ListNode curr = dummy;
    for (int i = 0; i < reversedSumStr.length(); i++) {
        int digit = Character.getNumericValue(reversedSumStr.charAt(i));
        curr.next = new ListNode(digit);
        curr = curr.next;
    }

    return dummy.next;
}

// Helper method to extract numbers from the linked list into a standard number string
private String getReversedNumberString(ListNode head) {
    StringBuilder sb = new StringBuilder();
    ListNode curr = head;
    while (curr != null) {
        sb.append(curr.val);
        curr = curr.next;
    }
    // Since the list is reversed (least significant digit first),
    // reversing our appended string gives us the actual number representation.
    // e.g., List: 2 -> 4 -> 3 (representing 342)
    // sb initially builds "243". Reversing it gives "342".
    return sb.reverse().toString();
}'''),
  'Digit by digit with carry': dict(java='''
public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
    ListNode p1 = l1;
    ListNode p2 = l2;
    ListNode dummy = new ListNode(-1);
    ListNode pointer = dummy;
    int carry = 0;

    while(p1!=null && p2!=null){
        int sum = p1.val + p2.val + carry;
        carry = sum/10;
        ListNode temp = new ListNode(sum%10);
        pointer.next = temp;
        p1 = p1.next;
        p2 = p2.next;
        pointer = pointer.next;
    }

    if(p2!=null) p1 = p2;

    while(p1!=null){
        int sum = p1.val + carry;
        carry = sum/10;
        ListNode temp = new ListNode(sum%10);
        pointer.next = temp;
        pointer = pointer.next;
        p1 = p1.next;
    }

    if(carry>0){
        ListNode temp = new ListNode(carry);
        pointer.next = temp;
    }

    return dummy.next;
}'''),
 },
 'find-the-duplicate-number': {
  'Mark visited by negating': dict(java='''
public int findDuplicate(int[] nums) {
    int n = nums.length;
    int res = -1;

    for(int i=0; i<n; i++){
        int idx = Math.abs(nums[i])-1;
        if(nums[idx] <= 0){
            res = idx+1;
            break;
        }
        nums[idx] *= -1;
    }

    return res;
}'''),
  "Floyd's cycle detection": dict(java='''
public int findDuplicate(int[] nums) {

    int slow = nums[0];
    int fast = nums[0];

    do{
        slow = nums[slow];
        fast = nums[nums[fast]];
    }while(slow != fast);

    slow = nums[0];
    while(slow != fast){
        slow = nums[slow];
        fast = nums[fast];
    }

    return slow;
}'''),
 },
 'lru-cache': {
  'HashMap + doubly linked list': dict(java='''
class LRUCache {

    Node head;
    Node tail;
    HashMap<Integer, Node> map;
    int cap;

    public LRUCache(int capacity) {
        head = new Node(0,0);
        tail = new Node(0,0);
        head.next = tail;
        tail.prev = head;
        map = new HashMap<>();
        cap = capacity;
    }

    public int get(int key) {
        if(map.containsKey(key)){
            Node nn = map.get(key);
            removeNode(nn);
            addNode(nn);
            return nn.val;
        }
        return -1;
    }

    public void put(int key, int value) {
        Node nn = map.containsKey(key) ? map.get(key) : null;
        // if in map, update val and remove that node from there
        if(nn != null){
            nn.val = value;
            removeNode(nn);
        }
        // if not in map, check if size > cap remove last node
        else{
            nn = new Node(key, value);
            if(map.size() >= cap){
                Node lruNode = tail.prev;
                map.remove(lruNode.key);
                removeNode(lruNode);
            }
        }
        // finally add the node to head
        addNode(nn);
        map.put(key, nn);
    }

    // add always next to head
    public void addNode(Node nn){
        nn.next = head.next;
        nn.prev = head;
        head.next.prev = nn;
        head.next = nn;
    }

    // remove can be from anywhere
    public void removeNode(Node nn){
        nn.prev.next = nn.next;
        nn.next.prev = nn.prev;
    }
}

class Node{
    int key;
    int val;
    Node prev;
    Node next;

    Node(){}
    Node(int key, int val){
        this.key = key;
        this.val = val;
    }
}'''),
 },
}

# Approaches in the notes that the app did not have: slug -> list of (insert before this approach name, A(...) kwargs)
EXTRA = {}

# Sent in chat (not in Dsa.pdf).
YOURS['invert-binary-tree'] = {
  'Recursive DFS': dict(java='''
public TreeNode invertTree(TreeNode root) {

    if(root == null) return null;

    TreeNode left = invertTree(root.left);
    TreeNode right = invertTree(root.right);

    root.left = right;
    root.right = left;

    return root;
}'''),
}

YOURS['lowest-common-ancestor-of-a-binary-search-tree'] = {
  'Any binary tree (post-order)': dict(java='''
public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
    if(root == null || root == p || root == q) return root;

    TreeNode left = lowestCommonAncestor(root.left, p, q);
    TreeNode right = lowestCommonAncestor(root.right, p, q);

    if(left != null && right != null) return root;
    return left != null ? left : right;
}'''),
}

YOURS['task-scheduler'] = {
  'Max-heap simulation': dict(java='''
public int leastInterval(char[] tasks, int n) {
    int[] freqMap = new int[26];
    for(char i: tasks) freqMap[i-'A']++;
    PriorityQueue<Integer> pq = new PriorityQueue<>(Collections.reverseOrder());
    for(int i: freqMap){
        if(i>0) pq.offer(i);
    }
    Queue<int[]> coolDown = new ArrayDeque<>();

    int time = 0;
    while(!pq.isEmpty() || !coolDown.isEmpty()){

        if(!coolDown.isEmpty() && coolDown.peek()[1] == time){
            pq.offer(coolDown.poll()[0]);
        }

        if(!pq.isEmpty()){
            int remaining = pq.poll() - 1;
            if(remaining > 0){
                coolDown.offer(new int[]{remaining, time+n+1});
            }
        }

        time++;
    }

    return time;
}'''),
}

# Approaches your notes list (with no code) that the app already had as Claude's additions.
NOTES_LISTED = {
    'generate-parentheses': ['Dynamic programming'],
    'valid-sudoku': ['Bit masks'],
}
