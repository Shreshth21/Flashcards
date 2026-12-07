import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, grid, save

S_ = 'added'

# ---------------------------------------------------------------- Rotate Image
P('rotate-image', ['math', 'matrix'],
  """Rotate an n×n matrix 90° clockwise, in place (do not allocate another matrix).""",
  [('matrix = [[1,2,3],[4,5,6],[7,8,9]]', '[[7,4,1],[8,5,2],[9,6,3]]'), ('matrix = [[5,1,9,11],[2,4,8,10],[13,3,6,7],[15,14,12,16]]', '[[15,13,2,5],[14,3,4,1],[12,6,8,9],[16,7,10,11]]')],
  ['1 ≤ n ≤ 20'],
  ['Transpose + reverse'], 'A clockwise rotation equals a transpose (swap across the main diagonal) followed by reversing each row.',
  [
    A('Copy into a new matrix', 'Cell (r, c) moves to (c, n − 1 − r). Fill a copy, then write it back. Breaks the in-place rule but is the clearest mapping.', 'O(n²)', 'O(n²)', '''
      copy[c][n-1-r] = m[r][c] for all r, c
      write copy back into m''', '''
      public void rotate(int[][] matrix) {
          int n = matrix.length;
          int[][] copy = new int[n][n];
          for (int r = 0; r < n; r++)
              for (int c = 0; c < n; c++) copy[c][n - 1 - r] = matrix[r][c];
          for (int r = 0; r < n; r++) matrix[r] = copy[r];
      }''', source=S_),
    A('Rotate four cells at a time', 'Work layer by layer from the outside. For each position on the top edge, cycle the four corresponding cells (top ← left ← bottom ← right).', 'O(n²)', 'O(1)', '''
      for layer l in 0..n/2-1, with r = n-1-l:
        for i in 0..r-l-1:
          top = m[l][l+i]
          m[l][l+i] = m[r-i][l]          // left → top
          m[r-i][l] = m[r][r-i]          // bottom → left
          m[r][r-i] = m[l+i][r]          // right → bottom
          m[l+i][r] = top                // top → right''', '''
      public void rotate(int[][] matrix) {
          int n = matrix.length;
          for (int l = 0; l < n / 2; l++) {
              int r = n - 1 - l;
              for (int i = 0; i < r - l; i++) {
                  int top = matrix[l][l + i];
                  matrix[l][l + i] = matrix[r - i][l];
                  matrix[r - i][l] = matrix[r][r - i];
                  matrix[r][r - i] = matrix[l + i][r];
                  matrix[l + i][r] = top;
              }
          }
      }''', source=S_),
    A('Transpose, then reverse rows', 'Swap m[r][c] with m[c][r] for c > r, then reverse every row.', 'O(n²)', 'O(1)', '''
      for r, for c > r: swap m[r][c], m[c][r]
      for each row: reverse it''', '''
      public void rotate(int[][] matrix) {
          int n = matrix.length;
          for (int r = 0; r < n; r++)
              for (int c = r + 1; c < n; c++) {
                  int t = matrix[r][c];
                  matrix[r][c] = matrix[c][r];
                  matrix[c][r] = t;
              }
          for (int[] row : matrix)
              for (int i = 0, j = n - 1; i < j; i++, j--) {
                  int t = row[i];
                  row[i] = row[j];
                  row[j] = t;
              }
      }''', source=S_, optimal=True),
  ],
  ['Transpose only the upper triangle (c > r), or every pair is swapped twice.', 'Counter-clockwise = transpose then reverse each column (or reverse rows first).'])
T('rotate-image', [('int[][] m = new int[][]{{1,2,3},{4,5,6},{7,8,9}}; new C().rotate(m); return m;', '[[7,4,1],[8,5,2],[9,6,3]]'), ('int[][] m = new int[][]{{5,1,9,11},{2,4,8,10},{13,3,6,7},{15,14,12,16}}; new C().rotate(m); return m;', '[[15,13,2,5],[14,3,4,1],[12,6,8,9],[16,7,10,11]]'), ('int[][] m = new int[][]{{1}}; new C().rotate(m); return m;', '[[1]]')])

m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]; S = Steps()
S.add('Rotate clockwise = transpose, then reverse each row.', grid(m))
for r in range(3):
    for c in range(r + 1, 3):
        m[r][c], m[c][r] = m[c][r], m[r][c]
        S.add(f'Transpose: swap ({r},{c}) with ({c},{r}).', grid(m, {(r, c): 'active', (c, r): 'active', **{(i, i): 'muted' for i in range(3)}}))
for r in range(3):
    m[r].reverse()
    S.add(f'Reverse row {r}.', grid(m, {(r, c): 'active' for c in range(3)}))
S.add('Rotated 90° clockwise.', grid(m, {(r, c): 'found' for r in range(3) for c in range(3)}))
save('rotate-image', 'matrix = [[1,2,3],[4,5,6],[7,8,9]]', S)

# ---------------------------------------------------------------- Spiral Matrix
P('spiral-matrix', ['matrix', 'simulation'],
  """Return all elements of an m×n matrix in spiral order (clockwise from the top-left).""",
  [('matrix = [[1,2,3],[4,5,6],[7,8,9]]', '[1,2,3,6,9,8,7,4,5]'), ('matrix = [[1,2,3,4],[5,6,7,8],[9,10,11,12]]', '[1,2,3,4,8,12,11,10,9,5,6,7]')],
  ['1 ≤ m, n ≤ 10'],
  ['Shrinking boundaries'], 'Keep top, bottom, left, right walls. Walk the top row, right column, bottom row, left column, shrinking the matching wall after each.',
  [
    A('Walk with a direction and visited grid', 'Move in the current direction; turn right when the next cell is out of bounds or visited.', 'O(m·n)', 'O(m·n)', '''
      dirs = right, down, left, up; d = 0; (r, c) = (0, 0)
      repeat m·n times:
        add m[r][c]; seen[r][c] = true
        if next cell invalid or seen: d = (d + 1) % 4
        step''', '''
      public List<Integer> spiralOrder(int[][] matrix) {
          int m = matrix.length, n = matrix[0].length;
          int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
          boolean[][] seen = new boolean[m][n];
          List<Integer> res = new ArrayList<>();
          int r = 0, c = 0, d = 0;
          for (int k = 0; k < m * n; k++) {
              res.add(matrix[r][c]);
              seen[r][c] = true;
              int nr = r + dirs[d][0], nc = c + dirs[d][1];
              if (nr < 0 || nc < 0 || nr >= m || nc >= n || seen[nr][nc]) {
                  d = (d + 1) % 4;
                  nr = r + dirs[d][0];
                  nc = c + dirs[d][1];
              }
              r = nr;
              c = nc;
          }
          return res;
      }''', source=S_),
    A('Shrinking boundaries', 'top row (left→right), right column (top→bottom), bottom row (right→left), left column (bottom→top). Check the bounds again before the last two, for single rows or columns.', 'O(m·n)', 'O(1) extra', '''
      top, bottom, left, right = 0, m-1, 0, n-1
      while top <= bottom and left <= right:
        top row left→right; top++
        right col top→bottom; right--
        if top <= bottom: bottom row right→left; bottom--
        if left <= right: left col bottom→top; left++''', '''
      public List<Integer> spiralOrder(int[][] matrix) {
          List<Integer> res = new ArrayList<>();
          int top = 0, bottom = matrix.length - 1, left = 0, right = matrix[0].length - 1;
          while (top <= bottom && left <= right) {
              for (int c = left; c <= right; c++) res.add(matrix[top][c]);
              top++;
              for (int r = top; r <= bottom; r++) res.add(matrix[r][right]);
              right--;
              if (top <= bottom) {
                  for (int c = right; c >= left; c--) res.add(matrix[bottom][c]);
                  bottom--;
              }
              if (left <= right) {
                  for (int r = bottom; r >= top; r--) res.add(matrix[r][left]);
                  left++;
              }
          }
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Without the two inner checks, a single remaining row or column is visited twice.'])
T('spiral-matrix', [('new C().spiralOrder(new int[][]{{1,2,3},{4,5,6},{7,8,9}})', '[1,2,3,6,9,8,7,4,5]'), ('new C().spiralOrder(new int[][]{{1,2,3,4},{5,6,7,8},{9,10,11,12}})', '[1,2,3,4,8,12,11,10,9,5,6,7]'), ('new C().spiralOrder(new int[][]{{1},{2},{3}})', '[1,2,3]'), ('new C().spiralOrder(new int[][]{{1,2,3}})', '[1,2,3]')])

M = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]; S = Steps(); out = []; seen = set()
top, bottom, left, right = 0, 2, 0, 3
S.add('Walls: top, bottom, left, right. Peel one edge at a time.', grid(M))
def edge(cells, msg):
    for p in cells: out.append(M[p[0]][p[1]]); seen.add(p)
    S.add(msg, grid(M, {**{p: 'done' for p in seen}, **{p: 'active' for p in cells}}), text('output', out))
while top <= bottom and left <= right:
    edge([(top, c) for c in range(left, right + 1)], f'Top row {top}, left → right.'); top += 1
    edge([(r, right) for r in range(top, bottom + 1)], f'Right column {right}, top → bottom.'); right -= 1
    if top <= bottom: edge([(bottom, c) for c in range(right, left - 1, -1)], f'Bottom row {bottom}, right → left.'); bottom -= 1
    if left <= right: edge([(r, left) for r in range(bottom, top - 1, -1)], f'Left column {left}, bottom → top.'); left += 1
S.add('Every cell visited once.', grid(M, {p: 'found' for p in seen}), text('output', out))
save('spiral-matrix', '3×4 matrix', S)

# ---------------------------------------------------------------- Set Matrix Zeroes
P('set-matrix-zeroes', ['matrix', 'array'],
  """If a cell is 0, set its whole row and column to 0. Do it in place.""",
  [('matrix = [[1,1,1],[1,0,1],[1,1,1]]', '[[1,0,1],[0,0,0],[1,0,1]]'), ('matrix = [[0,1,2,0],[3,4,5,2],[1,3,1,5]]', '[[0,0,0,0],[0,4,5,0],[0,3,1,0]]')],
  ['1 ≤ m, n ≤ 200'],
  ['Use the first row/column as markers'], 'You need to remember which rows and columns contain a zero. Store those flags in the matrix\'s own first row and first column, plus one extra flag for the first column itself.',
  [
    A('Copy the matrix', 'Scan a copy for zeros and write zeros into the original.', 'O(m·n·(m + n))', 'O(m·n)', '''
      copy = clone(m)
      for each (r, c) with copy[r][c] == 0: zero row r and column c in m''', '''
      public void setZeroes(int[][] matrix) {
          int m = matrix.length, n = matrix[0].length;
          int[][] copy = new int[m][];
          for (int r = 0; r < m; r++) copy[r] = matrix[r].clone();
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  if (copy[r][c] == 0) {
                      for (int k = 0; k < n; k++) matrix[r][k] = 0;
                      for (int k = 0; k < m; k++) matrix[k][c] = 0;
                  }
      }''', source=S_),
    A('Row and column flag arrays', 'One pass records zero rows and columns in two boolean arrays; a second pass writes zeros.', 'O(m·n)', 'O(m + n)', '''
      rows[r] = cols[c] = true for each zero
      m[r][c] = 0 if rows[r] or cols[c]''', '''
      public void setZeroes(int[][] matrix) {
          int m = matrix.length, n = matrix[0].length;
          boolean[] rows = new boolean[m], cols = new boolean[n];
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  if (matrix[r][c] == 0) rows[r] = cols[c] = true;
          for (int r = 0; r < m; r++)
              for (int c = 0; c < n; c++)
                  if (rows[r] || cols[c]) matrix[r][c] = 0;
      }''', source=S_),
    A('Markers in row 0 and column 0', 'firstCol remembers whether column 0 itself had a zero. Mark m[r][0] and m[0][c] for each zero. Fill from the bottom-right so markers are read before they are overwritten.', 'O(m·n)', 'O(1)', '''
      firstCol = any m[r][0] == 0
      for r, for c >= 1: if m[r][c] == 0: m[r][0] = m[0][c] = 0
      for r from m-1 down, c from n-1 down to 1:
        if m[r][0] == 0 or m[0][c] == 0: m[r][c] = 0
        (then) if firstCol: m[r][0] = 0''', '''
      public void setZeroes(int[][] matrix) {
          int m = matrix.length, n = matrix[0].length;
          boolean firstCol = false;
          for (int r = 0; r < m; r++) {
              if (matrix[r][0] == 0) firstCol = true;
              for (int c = 1; c < n; c++)
                  if (matrix[r][c] == 0) matrix[r][0] = matrix[0][c] = 0;
          }
          for (int r = m - 1; r >= 0; r--) {
              for (int c = n - 1; c >= 1; c--)
                  if (matrix[r][0] == 0 || matrix[0][c] == 0) matrix[r][c] = 0;
              if (firstCol) matrix[r][0] = 0;
          }
      }''', source=S_, optimal=True),
  ],
  ['m[0][0] cannot represent both "row 0" and "column 0": that is why firstCol exists.', 'Process row 0 last (bottom-up), since it holds the column markers.'])
T('set-matrix-zeroes', [('int[][] m = new int[][]{{1,1,1},{1,0,1},{1,1,1}}; new C().setZeroes(m); return m;', '[[1,0,1],[0,0,0],[1,0,1]]'), ('int[][] m = new int[][]{{0,1,2,0},{3,4,5,2},{1,3,1,5}}; new C().setZeroes(m); return m;', '[[0,0,0,0],[0,4,5,0],[0,3,1,0]]'), ('int[][] m = new int[][]{{1,0}}; new C().setZeroes(m); return m;', '[[0,0]]'), ('int[][] m = new int[][]{{1},{0}}; new C().setZeroes(m); return m;', '[[0],[0]]')])

M = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]; S = Steps()
S.add('Zeros at (0,0) and (0,3). Use row 0 / column 0 as markers.', grid(M, {(0, 0): 'bad', (0, 3): 'bad'}))
S.add('Column 0 contains a zero → firstCol = true. Markers: row 0 is marked by m[0][0], columns 0 and 3 by m[0][0] and m[0][3].', grid(M, {(0, 0): 'active', (0, 3): 'active'}), firstCol='true')
for r in range(2, -1, -1):
    for c in range(3, 0, -1):
        if M[r][0] == 0 or M[0][c] == 0: M[r][c] = 0
    M[r][0] = 0
    S.add(f'Row {r}: zero cells whose row or column is marked; firstCol zeroes m[{r}][0].', grid(M, {(r, c): 'active' for c in range(4)}), firstCol='true')
S.add('Done in place.', grid(M, {(r, c): 'found' for r in range(3) for c in range(4) if M[r][c] == 0}))
save('set-matrix-zeroes', 'matrix = [[0,1,2,0],[3,4,5,2],[1,3,1,5]]', S)

# ---------------------------------------------------------------- Happy Number
P('happy-number', ['math', 'hash-table', 'two-pointers'],
  """Repeatedly replace n by the sum of the squares of its digits. n is happy if this reaches 1; otherwise it loops forever. Return whether n is happy.""",
  [('n = 19', 'true (1+81=82 → 68 → 100 → 1)'), ('n = 2', 'false')],
  ['1 ≤ n ≤ 2³¹ − 1'],
  ['Cycle detection'], 'The sequence either reaches 1 or enters a cycle (values quickly drop below 243). Detect the cycle like a linked list: a set, or slow/fast pointers.',
  [
    A('Hash set of seen values', 'Step until you hit 1 (happy) or a value you have seen (cycle).', 'O(log n)', 'O(log n)', '''
      seen = {}
      while n != 1 and n not in seen: seen.add(n); n = next(n)
      return n == 1''', '''
      public boolean isHappy(int n) {
          Set<Integer> seen = new HashSet<>();
          while (n != 1 && seen.add(n)) n = next(n);
          return n == 1;
      }

      private int next(int n) {
          int sum = 0;
          for (; n > 0; n /= 10) sum += (n % 10) * (n % 10);
          return sum;
      }''', source=S_),
    A("Floyd's slow and fast", 'slow = next(n), fast = next(next(n)) until they meet. Happy if they meet at 1.', 'O(log n)', 'O(1)', '''
      slow = n; fast = next(n)
      while fast != 1 and slow != fast: slow = next(slow); fast = next(next(fast))
      return fast == 1''', '''
      public boolean isHappy(int n) {
          int slow = n, fast = next(n);
          while (fast != 1 && slow != fast) {
              slow = next(slow);
              fast = next(next(fast));
          }
          return fast == 1;
      }

      private int next(int n) {
          int sum = 0;
          for (; n > 0; n /= 10) sum += (n % 10) * (n % 10);
          return sum;
      }''', source=S_, optimal=True),
  ],
  ['1 maps to 1, so once fast hits 1 it stays there.'])
T('happy-number', [('new C().isHappy(19)', 'true'), ('new C().isHappy(2)', 'false'), ('new C().isHappy(1)', 'true'), ('new C().isHappy(7)', 'true'), ('new C().isHappy(2147483647)', 'false')])

def nxt(x): return sum(int(d) ** 2 for d in str(x))
S = Steps(); n = 19; seq = [n]
S.add('Replace n with the sum of squares of its digits until 1 or a repeat.', text('sequence', seq))
while n != 1:
    d = ' + '.join(f'{c}²' for c in str(n)); n = nxt(n); seq.append(n)
    S.add(f'{d} = {n}.', text('sequence', seq), n=n)
S.add('Reached 1: 19 is happy.', text('sequence', seq), answer='true')
save('happy-number', 'n = 19', S)

# ---------------------------------------------------------------- Plus One
P('plus-one', ['math', 'array'],
  """A large non-negative integer is given as an array of digits (most significant first, no leading zeros). Add one and return the resulting digits.""",
  [('digits = [1,2,3]', '[1,2,4]'), ('digits = [9,9]', '[1,0,0]')],
  ['1 ≤ digits.length ≤ 100'],
  ['Carry from the right'], 'Only trailing 9s cause carries. Turn them into 0s; the first non-9 digit gets +1 and you are done. All 9s → a new leading 1.',
  [
    A('General addition with carry', 'Add 1 at the last digit, then propagate the carry through every digit; prepend if a carry remains.', 'O(n)', 'O(n)', '''
      carry = 1
      for i from n-1 down: s = digits[i] + carry; digits[i] = s % 10; carry = s / 10
      if carry: return [1] + digits
      return digits''', '''
      public int[] plusOne(int[] digits) {
          int carry = 1;
          for (int i = digits.length - 1; i >= 0; i--) {
              int s = digits[i] + carry;
              digits[i] = s % 10;
              carry = s / 10;
          }
          if (carry == 0) return digits;
          int[] res = new int[digits.length + 1];
          res[0] = 1;
          System.arraycopy(digits, 0, res, 1, digits.length);
          return res;
      }''', source=S_),
    A('Stop at the first non-9', 'From the right: a digit below 9 is incremented and you return. A 9 becomes 0 and you continue. If all were 9s, return 1 followed by zeros.', 'O(n)', 'O(1) unless all 9s', '''
      for i from n-1 down:
        if digits[i] < 9: digits[i] += 1; return digits
        digits[i] = 0
      return [1, 0, 0, ..., 0] (length n + 1)''', '''
      public int[] plusOne(int[] digits) {
          for (int i = digits.length - 1; i >= 0; i--) {
              if (digits[i] < 9) {
                  digits[i]++;
                  return digits;
              }
              digits[i] = 0;
          }
          int[] res = new int[digits.length + 1];
          res[0] = 1;
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Converting to int/long overflows for 100 digits.'])
T('plus-one', [('new C().plusOne(a(1,2,3))', '[1,2,4]'), ('new C().plusOne(a(9,9))', '[1,0,0]'), ('new C().plusOne(a(0))', '[1]'), ('new C().plusOne(a(4,3,9,9))', '[4,4,0,0]')])

d = [4, 3, 9, 9]; S = Steps()
S.add('Add one at the right end.', arr(d))
for i in range(3, -1, -1):
    if d[i] < 9:
        d[i] += 1; S.add(f'{d[i] - 1} < 9: make it {d[i]} and stop.', arr(d, {'i': i}, marks={i: 'found'})); break
    d[i] = 0; S.add('9 + 1 = 10: write 0, carry left.', arr(d, {'i': i}, marks={i: 'active'}))
save('plus-one', 'digits = [4,3,9,9]', S)

# ---------------------------------------------------------------- Pow(x, n)
P('powx-n', ['math', 'recursion'],
  """Implement pow(x, n): x raised to the integer power n (n can be negative).""",
  [('x = 2.0, n = 10', '1024.0'), ('x = 2.1, n = 3', '9.261'), ('x = 2.0, n = -2', '0.25')],
  ['−100 < x < 100', '−2³¹ ≤ n ≤ 2³¹ − 1'],
  ['Fast exponentiation'], 'x^n = (x²)^(n/2), times one more x if n is odd. Halving n each step gives O(log n).',
  [
    A('Multiply n times', 'Multiply x into the result |n| times; invert for negative n.', 'O(n)', 'O(1)', '''
      res = 1; repeat |n| times: res *= x
      return n < 0 ? 1 / res : res''', '''
      public double myPow(double x, int n) {
          long N = Math.abs((long) n);
          double res = 1;
          for (long i = 0; i < N; i++) res *= x;
          return n < 0 ? 1 / res : res;
      }''', source=S_),
    A('Recursive halving', 'half = pow(x, n / 2); return half² (times x if n is odd).', 'O(log n)', 'O(log n)', '''
      pow(x, N): if N == 0: return 1
        half = pow(x, N / 2)
        return N odd ? half * half * x : half * half
      return n < 0 ? 1 / pow(x, -n) : pow(x, n)''', '''
      public double myPow(double x, int n) {
          long N = n;
          double r = pow(x, Math.abs(N));
          return N < 0 ? 1 / r : r;
      }

      private double pow(double x, long n) {
          if (n == 0) return 1;
          double half = pow(x, n / 2);
          return n % 2 == 0 ? half * half : half * half * x;
      }''', source=S_),
    A('Iterative binary exponentiation', 'Walk the bits of |n|: when the low bit is 1, multiply the result by the current x; then square x and shift n.', 'O(log n)', 'O(1)', '''
      N = |n| (as long); res = 1
      while N > 0:
        if N & 1: res *= x
        x *= x; N >>= 1
      return n < 0 ? 1 / res : res''', '''
      public double myPow(double x, int n) {
          long N = Math.abs((long) n);
          double res = 1;
          while (N > 0) {
              if ((N & 1) == 1) res *= x;
              x *= x;
              N >>= 1;
          }
          return n < 0 ? 1 / res : res;
      }''', source=S_, optimal=True),
  ],
  ['−2³¹ cannot be negated as an int: widen to long first.'])
T('powx-n', [('new C().myPow(2.0,10)', '1024.0'), ('Math.abs(new C().myPow(2.1,3) - 9.261) < 1e-9', 'true'), ('new C().myPow(2.0,-2)', '0.25'), ('new C().myPow(5.0,0)', '1.0')])

S = Steps(); x = 2; N = 10; res = 1
S.add('2^10: walk the bits of 10 = 1010₂. Square x each step; multiply into the result when the bit is 1.', arr([1, 0, 1, 0], label='bits of n'), res=res, x=x, n=N)
k = 3
while N > 0:
    bit = N & 1
    if bit: res *= x
    S.add(f'Low bit {bit}: ' + (f'result ×= {x} → {res}. ' if bit else 'skip. ') + f'Square x → {x * x}.', arr([1, 0, 1, 0], marks={k: 'active' if bit else 'muted'}, label='bits of n'), res=res, x=x * x, n=N >> 1)
    x *= x; N >>= 1; k -= 1
S.add('2^10 = 1024 in 4 steps instead of 10.', arr([1, 0, 1, 0], marks={0: 'found', 2: 'found'}, label='bits of n'), res=res)
save('powx-n', 'x = 2, n = 10', S)

# ---------------------------------------------------------------- Multiply Strings
P('multiply-strings', ['math', 'string', 'simulation'],
  """Multiply two non-negative integers given as strings and return the product as a string, without converting the inputs to integers directly.""",
  [('num1 = "2", num2 = "3"', '"6"'), ('num1 = "123", num2 = "456"', '"56088"')],
  ['1 ≤ lengths ≤ 200', 'No leading zeros except "0" itself'],
  ['Grade-school multiplication into a digit array'], 'Digit i of num1 times digit j of num2 lands at positions i + j and i + j + 1 of the result. Accumulate all products, then carry.',
  [
    A('Sum of shifted partial products', 'Multiply num1 by each digit of num2 (as a string), append zeros for its place, and add the strings together.', 'O(m·n + n·(m + n))', 'O(m + n)', '''
      total = "0"
      for j, digit d of num2 from the right:
        part = num1 * d (string), followed by j zeros
        total = addStrings(total, part)''', '''
      public String multiply(String num1, String num2) {
          if (num1.equals("0") || num2.equals("0")) return "0";
          String total = "0";
          for (int j = num2.length() - 1, shift = 0; j >= 0; j--, shift++) {
              StringBuilder part = new StringBuilder();
              int d = num2.charAt(j) - '0', carry = 0;
              for (int i = num1.length() - 1; i >= 0; i--) {
                  int p = (num1.charAt(i) - '0') * d + carry;
                  part.append(p % 10);
                  carry = p / 10;
              }
              if (carry > 0) part.append(carry);
              part.reverse();
              for (int k = 0; k < shift; k++) part.append('0');
              total = add(total, part.toString());
          }
          return total;
      }

      private String add(String a, String b) {
          StringBuilder sb = new StringBuilder();
          int i = a.length() - 1, j = b.length() - 1, carry = 0;
          while (i >= 0 || j >= 0 || carry > 0) {
              int s = carry + (i >= 0 ? a.charAt(i--) - '0' : 0) + (j >= 0 ? b.charAt(j--) - '0' : 0);
              sb.append(s % 10);
              carry = s / 10;
          }
          return sb.reverse().toString();
      }''', source=S_),
    A('Position array', 'res has m + n slots. For each pair (i, j) from the right, add the product to res[i + j + 1], push the carry into res[i + j]. Skip leading zeros when building the string.', 'O(m·n)', 'O(m + n)', '''
      res = [0] * (m + n)
      for i from m-1 down, j from n-1 down:
        sum = d1[i] * d2[j] + res[i+j+1]
        res[i+j+1] = sum % 10; res[i+j] += sum / 10
      strip leading zeros; return as string (or "0")''', '''
      public String multiply(String num1, String num2) {
          int m = num1.length(), n = num2.length();
          int[] res = new int[m + n];
          for (int i = m - 1; i >= 0; i--)
              for (int j = n - 1; j >= 0; j--) {
                  int sum = (num1.charAt(i) - '0') * (num2.charAt(j) - '0') + res[i + j + 1];
                  res[i + j + 1] = sum % 10;
                  res[i + j] += sum / 10;
              }
          StringBuilder sb = new StringBuilder();
          for (int d : res) if (!(sb.length() == 0 && d == 0)) sb.append(d);
          return sb.length() == 0 ? "0" : sb.toString();
      }''', source=S_, optimal=True),
  ],
  ['Anything times "0" is "0", not "000".', 'The product of m- and n-digit numbers has at most m + n digits.'])
T('multiply-strings', [('new C().multiply("2","3")', '6'), ('new C().multiply("123","456")', '56088'), ('new C().multiply("0","9999")', '0'), ('new C().multiply("99","99")', '9801'), ('new C().multiply("123456789","987654321")', '121932631112635269')])

n1, n2 = '12', '34'; res = [0] * 4; S = Steps()
S.add('Digit i of 12 × digit j of 34 adds into slots i + j and i + j + 1.', arr(list(n1), label='num1'), arr(list(n2), label='num2'), arr(res, label='result slots'))
for i in range(1, -1, -1):
    for j in range(1, -1, -1):
        sm = int(n1[i]) * int(n2[j]) + res[i + j + 1]; res[i + j + 1] = sm % 10; res[i + j] += sm // 10
        S.add(f'{n1[i]} × {n2[j]} = {int(n1[i]) * int(n2[j])}: slot {i + j + 1} = {res[i + j + 1]}, carry {sm // 10} into slot {i + j}.', arr(list(n1), marks={i: 'active'}, label='num1'), arr(list(n2), marks={j: 'active'}, label='num2'), arr(res, marks={i + j: 'window', i + j + 1: 'active'}, label='result slots'))
S.add('Strip the leading zero: "408".', arr(res, marks={1: 'found', 2: 'found', 3: 'found', 0: 'muted'}, label='result slots'), answer='"408"')
save('multiply-strings', 'num1 = "12", num2 = "34"', S)

# ---------------------------------------------------------------- Detect Squares
P('detect-squares', ['design', 'hash-table', 'math'],
  """Design a structure that stores points (duplicates allowed). add(point) stores a point. count(point) returns how many ways to choose three stored points that, with the query point, form an axis-aligned square of positive area.""",
  [('add [3,10], add [11,2], add [3,2], count [11,10]', '1'), ('count [14,8]', '0'), ('add [11,2] again, count [11,10]', '2 (duplicates count separately)')],
  ['Coordinates 0..1000', 'At most 3000 calls'],
  ['Hash map + diagonal enumeration'], 'Fix the query (px, py). Every stored point (x, y) with |x − px| == |y − py| > 0 can be the opposite corner; the other two corners are (px, y) and (x, py). Multiply their counts.',
  [
    A('Check every pair of stored points', 'Keep a list of points and a count map. For each stored point, treat it as the diagonal corner and look up the other two corners.', 'add O(1), count O(n)', 'O(n)', '''
      add: list.add(p); cnt[p] += 1
      count(px, py): for each (x, y) in list:
        if |x - px| == |y - py| != 0: res += cnt[(px, y)] * cnt[(x, py)]''', '''
      class DetectSquares {
          private final List<int[]> points = new ArrayList<>();
          private final Map<Long, Integer> cnt = new HashMap<>();

          public DetectSquares() {}

          private long key(int x, int y) { return (long) x * 2001 + y; }

          public void add(int[] point) {
              points.add(point);
              cnt.merge(key(point[0], point[1]), 1, Integer::sum);
          }

          public int count(int[] point) {
              int px = point[0], py = point[1], res = 0;
              for (int[] p : points) {
                  int x = p[0], y = p[1];
                  if (Math.abs(x - px) != Math.abs(y - py) || x == px) continue;
                  res += cnt.getOrDefault(key(px, y), 0) * cnt.getOrDefault(key(x, py), 0);
              }
              return res;
          }
      }''', source=S_),
    A('Count map + distinct diagonals', 'Same idea, but iterate over DISTINCT stored points (map entries) and multiply by that point\'s own count, so duplicates are not re-scanned.', 'add O(1), count O(distinct points)', 'O(distinct points)', '''
      cnt[(x, y)] += 1 on add
      count(px, py): for each distinct (x, y) with |x-px| == |y-py| != 0:
        res += cnt[(x, y)] * cnt[(px, y)] * cnt[(x, py)]''', '''
      class DetectSquares {
          private final Map<Long, Integer> cnt = new HashMap<>();

          public DetectSquares() {}

          private long key(int x, int y) { return (long) x * 2001 + y; }

          public void add(int[] point) {
              cnt.merge(key(point[0], point[1]), 1, Integer::sum);
          }

          public int count(int[] point) {
              int px = point[0], py = point[1], res = 0;
              for (Map.Entry<Long, Integer> e : cnt.entrySet()) {
                  int x = (int) (e.getKey() / 2001), y = (int) (e.getKey() % 2001);
                  if (Math.abs(x - px) != Math.abs(y - py) || x == px) continue;
                  res += e.getValue() * cnt.getOrDefault(key(px, y), 0) * cnt.getOrDefault(key(x, py), 0);
              }
              return res;
          }
      }''', source=S_, optimal=True),
  ],
  ['Skip x == px (zero area).', 'Duplicates multiply: two copies of a corner double the count.'])
DS = 'C d = new C(); d.add(a(3,10)); d.add(a(11,2)); d.add(a(3,2)); int x = d.count(a(11,10)); int y = d.count(a(14,8)); d.add(a(11,2)); int z = d.count(a(11,10)); return x + "," + y + "," + z;'
T('detect-squares', [(DS, '1,0,2'), ('C d = new C(); d.add(a(0,0)); d.add(a(1,1)); d.add(a(1,0)); d.add(a(0,2)); d.add(a(2,0)); d.add(a(2,2)); return d.count(a(0,1)) + "," + d.count(a(2,2)) + "," + d.count(a(1,0));', '1,1,0')])

S = Steps()
pts = {(3, 10): 1, (11, 2): 2, (3, 2): 1}
cells = [['' for _ in range(5)] for _ in range(5)]
def place(x, y): return (4 - (y - 2) // 2, (x - 3) // 2)
lab = {(3, 10): '3,10', (11, 2): '11,2 ×2', (3, 2): '3,2', (11, 10): 'q'}
for p, t in lab.items():
    r, c = place(*p); cells[r][c] = t
S.add('Stored: (3,10), (11,2) twice, (3,2). Query q = (11,10).', grid(cells, {place(11, 10): 'active'}, label='plane (scaled)'))
S.add('Try (3,2) as the diagonal corner: |3 − 11| = |2 − 10| = 8, a square.', grid(cells, {place(11, 10): 'active', place(3, 2): 'window'}, label='plane (scaled)'))
S.add('The other corners are (11,2) ×2 and (3,10) ×1: 1 × 2 × 1 = 2 squares.', grid(cells, {place(11, 10): 'found', place(3, 2): 'found', place(11, 2): 'found', place(3, 10): 'found'}, label='plane (scaled)'), count=2)
save('detect-squares', 'points (3,10), (11,2)×2, (3,2); query (11,10)', S)
