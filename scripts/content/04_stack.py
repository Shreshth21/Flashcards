from lib import A, P

P('valid-parentheses', ['stack', 'string'],
  """Given a string of only '(', ')', '{', '}', '[' and ']', return true if every bracket is closed by the same type, in the correct order, and every closing bracket has a matching opener.""",
  [('s = "()[]{}"', 'true'), ('s = "(]"', 'false'), ('s = "([)]"', 'false'), ('s = "{[]}"', 'true')],
  ['1 ≤ s.length ≤ 10⁴', 'Only bracket characters'],
  ['Stack'], 'The last bracket opened must be the first one closed (LIFO), so push openers and match each closer against the top of the stack.',
  [
    A('Remove pairs repeatedly', 'Keep deleting "()", "[]" and "{}" until nothing changes; valid if the string ends empty.', 'O(n²)', 'O(n)', '''
      while s contains "()" or "[]" or "{}":
        remove those pairs
      return s is empty''', '''
      public boolean isValid(String s) {
          String prev;
          do {
              prev = s;
              s = s.replace("()", "").replace("[]", "").replace("{}", "");
          } while (!s.equals(prev));
          return s.isEmpty();
      }''', source='added'),
    A('Stack', 'Push opening brackets. For a closing bracket, the top must be its matching opener: pop it, otherwise return false. Valid if the stack ends empty.', 'O(n)', 'O(n)', '''
      stack = empty
      for c in s:
        if c is an opener: push c
        else if stack empty or top != match(c): return false
        else pop
      return stack is empty''', '''
      public boolean isValid(String s) {
          Deque<Character> stack = new ArrayDeque<>();
          for (char c : s.toCharArray()) {
              if (c == '(' || c == '{' || c == '[') stack.push(c);
              else if (stack.isEmpty()) return false;
              else {
                  char top = stack.pop();
                  if ((c == ')' && top != '(') || (c == '}' && top != '{') || (c == ']' && top != '[')) return false;
              }
          }
          return stack.isEmpty();
      }''', optimal=True),
  ],
  ['Check the stack is empty before peeking: ")" alone must return false, not crash.', 'Return stack.isEmpty() at the end; "((" has no mismatch but is still invalid.'])

P('min-stack', ['stack', 'design'],
  """Design a stack that supports push, pop, top, and getMin (the smallest element in the stack), each in O(1) time.""",
  [('push(-2), push(0), push(-3), getMin(), pop(), top(), getMin()', '-3, 0, -2')],
  ['pop, top and getMin are only called on a non-empty stack', 'At most 3·10⁴ calls'],
  ['Stack', 'Design'], 'Remember the minimum that was in force before each new minimum, so popping the current minimum can restore the previous one instantly.',
  [
    A('Two stacks', 'One stack holds values, the other holds the minimum at each depth (push min(val, current min)). Pop both together.', 'O(1) per op', 'O(n)', '''
      push(v): vals.push(v); mins.push(min(v, mins.top or v))
      pop():  vals.pop(); mins.pop()
      top():  vals.top
      getMin(): mins.top''', '''
      class MinStack {
          private final Deque<Integer> vals = new ArrayDeque<>(), mins = new ArrayDeque<>();

          public void push(int val) {
              vals.push(val);
              mins.push(mins.isEmpty() ? val : Math.min(val, mins.peek()));
          }
          public void pop() { vals.pop(); mins.pop(); }
          public int top() { return vals.peek(); }
          public int getMin() { return mins.peek(); }
      }'''),
    A('One stack, store previous min in pairs', 'Keep min in a variable. When pushing a value ≤ min, first push the old min, then update min. When popping a value equal to min, pop once more: that element is the previous min.', 'O(1) per op', 'O(n)', '''
      min = +infinity
      push(v):
        if v <= min: push(min); min = v
        push(v)
      pop():
        if pop() == min: min = pop()
      top(): peek()
      getMin(): min''', '''
      class MinStack {
          private final Deque<Integer> st = new ArrayDeque<>();
          private int min = Integer.MAX_VALUE;

          public void push(int val) {
              if (val <= min) {
                  st.push(min);
                  min = val;
              }
              st.push(val);
          }
          public void pop() {
              if (st.pop() == min) min = st.pop();
          }
          public int top() { return st.peek(); }
          public int getMin() { return min; }
      }''', optimal=True),
  ],
  ['Use <= (not <) when pushing, so duplicate minimums each save their own previous min.', 'With Deque<Integer>, compare with ==  only after unboxing to int (st.pop() == min works because min is an int).'])

P('evaluate-reverse-polish-notation', ['stack'],
  """Evaluate an arithmetic expression given in Reverse Polish Notation (operators come after their operands), as an array of tokens. Operators are +, -, *, /; division truncates toward zero. The expression is always valid.""",
  [('tokens = ["2","1","+","3","*"]', '9', '((2 + 1) * 3)'), ('tokens = ["4","13","5","/","+"]', '6', '(4 + (13 / 5))')],
  ['1 ≤ tokens.length ≤ 10⁴', 'Results fit in a 32-bit integer'],
  ['Stack'], 'Push numbers. On an operator, pop two: the first popped is the RIGHT operand. Push the result back; the final stack top is the answer.',
  [
    A('Stack', 'Numbers go on the stack; each operator pops a (right) then b (left) and pushes b op a.', 'O(n)', 'O(n)', '''
      for tok in tokens:
        if tok is an operator:
          a = pop(); b = pop()
          push(b op a)
        else: push(int(tok))
      return pop()''', '''
      public int evalRPN(String[] tokens) {
          Deque<Integer> st = new ArrayDeque<>();
          for (String t : tokens) {
              switch (t) {
                  case "+" -> st.push(st.pop() + st.pop());
                  case "*" -> st.push(st.pop() * st.pop());
                  case "-" -> { int a = st.pop(), b = st.pop(); st.push(b - a); }
                  case "/" -> { int a = st.pop(), b = st.pop(); st.push(b / a); }
                  default -> st.push(Integer.parseInt(t));
              }
          }
          return st.pop();
      }''', optimal=True),
  ],
  ['Order matters for - and /: the first pop is the right-hand operand (b − a, b / a).', 'Java integer division already truncates toward zero, matching the spec.'])

P('generate-parentheses', ['backtracking', 'recursion'],
  """Given n, return every string of n pairs of parentheses that is well-formed (balanced).""",
  [('n = 3', '["((()))","(()())","(())()","()(())","()()()"]'), ('n = 1', '["()"]')],
  ['1 ≤ n ≤ 8'],
  ['Backtracking'], 'Build the string one char at a time: add "(" while open < n, add ")" while close < open. Every leaf at length 2n is valid.',
  [
    A('Generate all, then filter', 'Build all 2^(2n) strings of ( and ), keep the balanced ones.', 'O(2^(2n) · n)', 'O(n) recursion', '''
      gen(cur):
        if len(cur) == 2n:
          if balanced(cur): res.add(cur)
          return
        gen(cur + "("); gen(cur + ")")''', '''
      public List<String> generateParenthesis(int n) {
          List<String> res = new ArrayList<>();
          gen("", n, res);
          return res;
      }

      private void gen(String cur, int n, List<String> res) {
          if (cur.length() == 2 * n) {
              if (balanced(cur)) res.add(cur);
              return;
          }
          gen(cur + "(", n, res);
          gen(cur + ")", n, res);
      }

      private boolean balanced(String s) {
          int bal = 0;
          for (char c : s.toCharArray()) {
              bal += c == '(' ? 1 : -1;
              if (bal < 0) return false;
          }
          return bal == 0;
      }''', source='added'),
    A('Backtracking with open/close counts', 'Only make valid moves: "(" if open < n, ")" if close < open. Add the string when open == close == n.', 'O(n · 4ⁿ / √n)', 'O(n) recursion', '''
      backtrack(cur, open, close):
        if open == n and close == n: res.add(cur); return
        if open < n:     backtrack(cur + "(", open + 1, close)
        if close < open: backtrack(cur + ")", open, close + 1)''', '''
      public List<String> generateParenthesis(int n) {
          List<String> res = new ArrayList<>();
          backtrack(res, new StringBuilder(), 0, 0, n);
          return res;
      }

      private void backtrack(List<String> res, StringBuilder cur, int open, int close, int n) {
          if (open == n && close == n) {
              res.add(cur.toString());
              return;
          }
          if (open < n) {
              cur.append('(');
              backtrack(res, cur, open + 1, close, n);
              cur.deleteCharAt(cur.length() - 1);
          }
          if (close < open) {
              cur.append(')');
              backtrack(res, cur, open, close + 1, n);
              cur.deleteCharAt(cur.length() - 1);
          }
      }''', optimal=True),
    A('Dynamic programming', 'Every valid string is "(" + A + ")" + B where A has i pairs and B has n−1−i pairs. Build dp[k] from smaller answers.', 'O(n · 4ⁿ / √n)', 'O(n · 4ⁿ / √n)', '''
      dp[0] = [""]
      for k in 1..n:
        for i in 0..k-1:
          for a in dp[i], b in dp[k-1-i]:
            dp[k].add("(" + a + ")" + b)
      return dp[n]''', '''
      public List<String> generateParenthesis(int n) {
          List<List<String>> dp = new ArrayList<>();
          dp.add(List.of(""));
          for (int k = 1; k <= n; k++) {
              List<String> cur = new ArrayList<>();
              for (int i = 0; i < k; i++)
                  for (String a : dp.get(i))
                      for (String b : dp.get(k - 1 - i))
                          cur.add("(" + a + ")" + b);
              dp.add(cur);
          }
          return dp.get(n);
      }''', source='added'),
  ],
  ['The condition for ")" is close < open, not close < n.', 'The count of results is the n-th Catalan number, which is where 4ⁿ/√n comes from; building each string adds a factor of n.'])

P('daily-temperatures', ['stack', 'monotonic-stack'],
  """Given daily temperatures, return an array where answer[i] is how many days you wait after day i for a warmer temperature, or 0 if none comes.""",
  [('temperatures = [73,74,75,71,69,72,76,73]', '[1,1,4,2,1,1,0,0]'), ('temperatures = [30,60,90]', '[1,1,0]')],
  ['1 ≤ n ≤ 10⁵', '30 ≤ temperatures[i] ≤ 100'],
  ['Monotonic stack'], 'The stack is a waiting list of colder days (indices with decreasing temps). A warmer day resolves everyone on the list who is colder than it.',
  [
    A('Brute force', 'For each day, scan forward for the first warmer day.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        for j in i+1..n-1:
          if t[j] > t[i]: res[i] = j - i; break''', '''
      public int[] dailyTemperatures(int[] t) {
          int n = t.length;
          int[] res = new int[n];
          for (int i = 0; i < n; i++)
              for (int j = i + 1; j < n; j++)
                  if (t[j] > t[i]) { res[i] = j - i; break; }
          return res;
      }'''),
    A('Monotonic decreasing stack', 'Push indices. Before pushing day i, pop every index whose temp is lower than t[i]; its answer is i − idx.', 'O(n)', 'O(n)', '''
      stack = empty (indices)
      for i in 0..n-1:
        while stack and t[stack.top] < t[i]:
          idx = pop(); res[idx] = i - idx
        push(i)
      return res''', '''
      public int[] dailyTemperatures(int[] t) {
          int n = t.length;
          int[] res = new int[n];
          Deque<Integer> st = new ArrayDeque<>();
          for (int i = 0; i < n; i++) {
              while (!st.isEmpty() && t[st.peek()] < t[i]) {
                  int idx = st.pop();
                  res[idx] = i - idx;
              }
              st.push(i);
          }
          return res;
      }''', optimal=True),
    A('Right to left with jumps', 'Walk from the right. To find the next warmer day for i, start at j = i + 1 and jump j += res[j] (skipping days already known to be colder). No stack needed.', 'O(n)', 'O(1) extra', '''
      hottest = 0
      for i from n-1 down to 0:
        if t[i] >= hottest: hottest = t[i]; continue   // nothing warmer ahead
        j = i + 1
        while t[j] <= t[i]: j += res[j]
        res[i] = j - i''', '''
      public int[] dailyTemperatures(int[] t) {
          int n = t.length, hottest = 0;
          int[] res = new int[n];
          for (int i = n - 1; i >= 0; i--) {
              if (t[i] >= hottest) {
                  hottest = t[i];
                  continue;
              }
              int j = i + 1;
              while (t[j] <= t[i]) j += res[j];
              res[i] = j - i;
          }
          return res;
      }''', source='added'),
  ],
  ['Store indices, not temperatures, so you can compute the gap.', 'Days left on the stack at the end keep answer 0.'])

P('car-fleet', ['stack', 'monotonic-stack', 'sorting'],
  """n cars drive toward target on a one-lane road; car i starts at position[i] with speed[i]. A faster car that catches a slower one ahead slows down and they move together as one fleet (also if they meet exactly at target). Return the number of fleets that arrive.""",
  [('target = 12, position = [10,8,0,5,3], speed = [2,4,1,1,3]', '3', 'Cars at 10 and 8 meet; 0 is alone; 5 and 3 meet.'), ('target = 10, position = [3], speed = [3]', '1')],
  ['1 ≤ n ≤ 10⁵', '0 < target ≤ 10⁶', 'All positions are distinct'],
  ['Sorting', 'Monotonic stack'], 'Look at cars from closest-to-target backwards. A car whose arrival time is not greater than the fleet ahead of it joins that fleet; a slower (later) car starts a new fleet.',
  [
    A('Brute force', 'Sort by position. A car starts its own fleet if its arrival time is greater than every car ahead of it.', 'O(n²)', 'O(n)', '''
      sort cars by position
      fleets = 0
      for each car i:
        if time[i] > max(time of every car ahead of i): fleets++''', '''
      public int carFleet(int target, int[] position, int[] speed) {
          int n = position.length;
          Integer[] idx = new Integer[n];
          for (int i = 0; i < n; i++) idx[i] = i;
          Arrays.sort(idx, Comparator.comparingInt(i -> position[i]));
          double[] time = new double[n];
          for (int i = 0; i < n; i++) time[i] = (double) (target - position[idx[i]]) / speed[idx[i]];
          int fleets = 0;
          for (int i = 0; i < n; i++) {
              boolean blocked = false;
              for (int j = i + 1; j < n; j++) if (time[j] >= time[i]) { blocked = true; break; }
              if (!blocked) fleets++;
          }
          return fleets;
      }'''),
    A('Sort + monotonic stack', 'Sort by position descending; push each arrival time, but pop it if it is ≤ the time on the top (it merges). The stack size is the fleet count.', 'O(n log n)', 'O(n)', '''
      pairs = (position, time) sorted by position desc
      stack = empty
      for (p, t) in pairs:
        push(t)
        if size >= 2 and stack.top <= stack.second: pop()
      return size''', '''
      public int carFleet(int target, int[] position, int[] speed) {
          int n = position.length;
          Integer[] idx = new Integer[n];
          for (int i = 0; i < n; i++) idx[i] = i;
          Arrays.sort(idx, (a, b) -> position[b] - position[a]);
          Deque<Double> st = new ArrayDeque<>();
          for (int i : idx) {
              double t = (double) (target - position[i]) / speed[i];
              if (st.isEmpty() || t > st.peek()) st.push(t);
          }
          return st.size();
      }'''),
    A('Sort + running fleet time', 'Same order (closest to target first) but only remember the current fleet\'s arrival time: a strictly later time starts a new fleet.', 'O(n log n)', 'O(n)', '''
      sort indices by position
      fleets = 0, cur = 0
      for i from n-1 down to 0:
        t = (target - pos[i]) / speed[i]
        if t > cur: fleets++; cur = t
      return fleets''', '''
      public int carFleet(int target, int[] position, int[] speed) {
          int n = position.length;
          Integer[] idx = new Integer[n];
          for (int i = 0; i < n; i++) idx[i] = i;
          Arrays.sort(idx, Comparator.comparingInt(i -> position[i]));
          int fleets = 0;
          double cur = 0;
          for (int k = n - 1; k >= 0; k--) {
              int i = idx[k];
              double t = (double) (target - position[i]) / speed[i];
              if (t > cur) {
                  fleets++;
                  cur = t;
              }
          }
          return fleets;
      }'''),
    A('Counting sort by position', 'Positions are < target, so store arrival times in an array indexed by position. Walk from target down to 0 with the same running-time rule.', 'O(n + target)', 'O(target)', '''
      time = double[target + 1] (0 = no car)
      for i: time[pos[i]] = (target - pos[i]) / speed[i]
      fleets = 0, cur = 0
      for p from target down to 0:
        if time[p] > cur: fleets++; cur = time[p]
      return fleets''', '''
      public int carFleet(int target, int[] position, int[] speed) {
          double[] time = new double[target + 1];
          for (int i = 0; i < position.length; i++)
              time[position[i]] = (double) (target - position[i]) / speed[i];
          int fleets = 0;
          double cur = 0;
          for (int p = target; p >= 0; p--) {
              if (time[p] > cur) {
                  fleets++;
                  cur = time[p];
              }
          }
          return fleets;
      }''', optimal=True),
  ],
  ['Use double for time: integer division merges cars that should not merge.', 'Equal arrival times merge (catching up exactly at target counts), so start a new fleet only on strictly greater time.'])

P('largest-rectangle-in-histogram', ['stack', 'monotonic-stack'],
  """Given bar heights of a histogram (each bar width 1), return the area of the largest rectangle that fits inside it.""",
  [('heights = [2,1,5,6,2,3]', '10', 'Bars 5 and 6: height 5 × width 2.'), ('heights = [2,4]', '4')],
  ['1 ≤ n ≤ 10⁵', '0 ≤ heights[i] ≤ 10⁴'],
  ['Monotonic stack'], "Each bar's best rectangle uses its full height and stretches until a shorter bar on each side: width = nextSmaller − prevSmaller − 1. A monotonic increasing stack finds both in one pass.",
  [
    A('Brute force over all ranges', 'For every start i, extend j and track the minimum height; area = min × width.', 'O(n²)', 'O(1)', '''
      best = 0
      for i in 0..n-1:
        minH = inf
        for j in i..n-1:
          minH = min(minH, h[j]); best = max(best, minH * (j - i + 1))''', '''
      public int largestRectangleArea(int[] h) {
          int best = 0;
          for (int i = 0; i < h.length; i++) {
              int minH = Integer.MAX_VALUE;
              for (int j = i; j < h.length; j++) {
                  minH = Math.min(minH, h[j]);
                  best = Math.max(best, minH * (j - i + 1));
              }
          }
          return best;
      }'''),
    A('Expand from each bar', 'For each bar, walk left and right while bars are at least as tall; area = h[i] × width.', 'O(n²)', 'O(1)', '''
      for i in 0..n-1:
        l = i; while l > 0 and h[l-1] >= h[i]: l--
        r = i; while r < n-1 and h[r+1] >= h[i]: r++
        best = max(best, h[i] * (r - l + 1))''', '''
      public int largestRectangleArea(int[] h) {
          int best = 0, n = h.length;
          for (int i = 0; i < n; i++) {
              int l = i, r = i;
              while (l > 0 && h[l - 1] >= h[i]) l--;
              while (r < n - 1 && h[r + 1] >= h[i]) r++;
              best = Math.max(best, h[i] * (r - l + 1));
          }
          return best;
      }'''),
    A('Previous/next smaller arrays', 'Two monotonic-stack passes (like Next Greater Element) give, for each bar, the first shorter bar on the left and on the right. area = (right − left − 1) × h[i].', 'O(n)', 'O(n)', '''
      pse[i] = index of previous smaller bar (or -1)    // stack pass left→right
      nse[i] = index of next smaller bar (or n)         // stack pass right→left
      best = max over i of (nse[i] - pse[i] - 1) * h[i]''', '''
      public int largestRectangleArea(int[] h) {
          int n = h.length;
          int[] pse = new int[n], nse = new int[n];
          Deque<Integer> st = new ArrayDeque<>();
          for (int i = 0; i < n; i++) {
              while (!st.isEmpty() && h[st.peek()] >= h[i]) st.pop();
              pse[i] = st.isEmpty() ? -1 : st.peek();
              st.push(i);
          }
          st.clear();
          for (int i = n - 1; i >= 0; i--) {
              while (!st.isEmpty() && h[st.peek()] >= h[i]) st.pop();
              nse[i] = st.isEmpty() ? n : st.peek();
              st.push(i);
          }
          int best = 0;
          for (int i = 0; i < n; i++) best = Math.max(best, (nse[i] - pse[i] - 1) * h[i]);
          return best;
      }'''),
    A('Single-pass monotonic stack', 'Keep an increasing stack of indices. When h[i] ≤ h[top], bar i is the next smaller for top: pop it (curr); the new top is its previous smaller; area = (i − pse − 1) × h[curr]. Flush the stack at the end with nse = n.', 'O(n)', 'O(n)', '''
      stack = empty
      for i in 0..n:            // i == n acts as height 0
        cur = (i == n) ? 0 : h[i]
        while stack and cur <= h[stack.top]:
          curr = pop()
          pse = stack.empty ? -1 : stack.top
          best = max(best, (i - pse - 1) * h[curr])
        push(i)
      return best''', '''
      public int largestRectangleArea(int[] h) {
          int n = h.length, best = 0;
          Deque<Integer> st = new ArrayDeque<>();
          for (int i = 0; i <= n; i++) {
              int cur = i == n ? 0 : h[i];
              while (!st.isEmpty() && cur <= h[st.peek()]) {
                  int curr = st.pop();
                  int pse = st.isEmpty() ? -1 : st.peek();
                  best = Math.max(best, (i - pse - 1) * h[curr]);
              }
              st.push(i);
          }
          return best;
      }''', optimal=True),
  ],
  ['Width is nse − pse − 1 (both boundaries are excluded).', "Don't forget the bars still on the stack at the end; using i == n with height 0 flushes them."])
