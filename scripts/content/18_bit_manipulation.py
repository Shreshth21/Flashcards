import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, save

S_ = 'added'

def bits(x, w=8):
    return [int(b) for b in format(x & ((1 << w) - 1), f'0{w}b')]

# ---------------------------------------------------------------- Single Number
P('single-number', ['bit-manipulation', 'array'],
  """Every element appears twice except one, which appears once. Find it in linear time and constant extra space.""",
  [('nums = [2,2,1]', '1'), ('nums = [4,1,2,1,2]', '4')],
  ['1 ≤ nums.length ≤ 3·10⁴', 'Exactly one element appears once'],
  ['XOR'], 'x ^ x = 0 and x ^ 0 = x, and XOR is order-independent. XOR everything: pairs cancel and the single number remains.',
  [
    A('Hash set', 'Add a number the first time, remove it the second time; the set ends with the single one.', 'O(n)', 'O(n)', '''
      for x in nums: if x in set: remove x else add x
      return the only element''', '''
      public int singleNumber(int[] nums) {
          Set<Integer> set = new HashSet<>();
          for (int x : nums) if (!set.remove(x)) set.add(x);
          return set.iterator().next();
      }''', source=S_),
    A('Sort and compare pairs', 'After sorting, pairs sit together; the first index where nums[i] != nums[i + 1] (stepping by 2) is the answer.', 'O(n log n)', 'O(log n) sort stack', '''
      sort
      for i = 0, 2, 4, ...: if i == n-1 or nums[i] != nums[i+1]: return nums[i]''', '''
      public int singleNumber(int[] nums) {
          Arrays.sort(nums);
          for (int i = 0; i < nums.length - 1; i += 2)
              if (nums[i] != nums[i + 1]) return nums[i];
          return nums[nums.length - 1];
      }''', source=S_),
    A('XOR everything', 'res = 0; res ^= x for every x.', 'O(n)', 'O(1)', '''
      res = 0
      for x in nums: res ^= x
      return res''', '''
      public int singleNumber(int[] nums) {
          int res = 0;
          for (int x : nums) res ^= x;
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Works for negative numbers too: XOR is bitwise.'])
T('single-number', [('new C().singleNumber(a(2,2,1))', '1'), ('new C().singleNumber(a(4,1,2,1,2))', '4'), ('new C().singleNumber(a(1))', '1'), ('new C().singleNumber(a(-3,7,7))', '-3')])

nums = [4, 1, 2, 1, 2]; S = Steps(); res = 0
S.add('XOR all numbers. Equal pairs cancel to 0.', arr(nums), arr(bits(res, 3), label='res (binary)'), res=0)
for i, x in enumerate(nums):
    res ^= x
    S.add(f'res ^= {x} ({format(x, "03b")}) → {res} ({format(res, "03b")}).', arr(nums, {'i': i}, marks={i: 'active'}), arr(bits(res, 3), label='res (binary)'), res=res)
S.add('The 1s and 2s cancelled; 4 is left.', arr(nums, marks={0: 'found'}), arr(bits(res, 3), label='res (binary)'), res=res)
save('single-number', 'nums = [4,1,2,1,2]', S)

# ---------------------------------------------------------------- Number of 1 Bits
P('number-of-1-bits', ['bit-manipulation'],
  """Return the number of set bits (1s) in the binary representation of a positive integer n (Hamming weight).""",
  [('n = 11', '3 (1011)'), ('n = 128', '1'), ('n = 2147483645', '30')],
  ['1 ≤ n ≤ 2³¹ − 1'],
  ['n & (n − 1)'], 'n & (n − 1) clears the lowest set bit. Count how many times you can do that before n is 0.',
  [
    A('Check all 32 bits', 'Test the lowest bit, shift right (unsigned), repeat 32 times.', 'O(32)', 'O(1)', '''
      for i in 0..31: count += n & 1; n >>>= 1''', '''
      public int hammingWeight(int n) {
          int count = 0;
          for (int i = 0; i < 32; i++) {
              count += n & 1;
              n >>>= 1;
          }
          return count;
      }''', source=S_),
    A('Clear the lowest set bit', 'while n != 0: n &= n − 1; count += 1. Loops once per 1-bit.', 'O(number of 1s)', 'O(1)', '''
      while n != 0: n &= n - 1; count += 1''', '''
      public int hammingWeight(int n) {
          int count = 0;
          while (n != 0) {
              n &= n - 1;
              count++;
          }
          return count;
      }''', source=S_, optimal=True),
  ],
  ['In Java use >>> (unsigned shift); >> keeps copying the sign bit for negative inputs.', 'Integer.bitCount(n) does this in one call.'])
T('number-of-1-bits', [('new C().hammingWeight(11)', '3'), ('new C().hammingWeight(128)', '1'), ('new C().hammingWeight(2147483645)', '30'), ('new C().hammingWeight(-3)', '31')])

n = 11; S = Steps(); count = 0
S.add('n = 11 = 1011. Each n &= n − 1 removes the lowest 1.', arr(bits(n, 4), label='n'), count=0)
while n:
    low = n & -n; n &= n - 1; count += 1
    S.add(f'Clear the lowest set bit (value {low}). count = {count}.', arr(bits(n, 4), marks={3 - (low.bit_length() - 1): 'bad'}, label='n'), count=count)
S.add(f'n is 0: {count} set bits.', arr(bits(n, 4), label='n'), count=count)
save('number-of-1-bits', 'n = 11', S)

# ---------------------------------------------------------------- Counting Bits
P('counting-bits', ['bit-manipulation', 'dynamic-programming'],
  """For every i from 0 to n, return the number of 1s in the binary representation of i.""",
  [('n = 2', '[0,1,1]'), ('n = 5', '[0,1,1,2,1,2]')],
  ['0 ≤ n ≤ 10⁵'],
  ['DP on bits'], 'i >> 1 drops the last bit, and that number is already computed: bits[i] = bits[i >> 1] + (i & 1).',
  [
    A('Count each number separately', 'Run the n & (n − 1) loop for every i.', 'O(n log n)', 'O(1) extra', '''
      for i in 0..n: res[i] = popcount(i)''', '''
      public int[] countBits(int n) {
          int[] res = new int[n + 1];
          for (int i = 0; i <= n; i++) {
              int x = i, c = 0;
              while (x != 0) {
                  x &= x - 1;
                  c++;
              }
              res[i] = c;
          }
          return res;
      }''', source=S_),
    A('DP: drop the last bit', 'res[i] = res[i >> 1] + (i & 1).', 'O(n)', 'O(1) extra', '''
      res[0] = 0
      for i in 1..n: res[i] = res[i >> 1] + (i & 1)''', '''
      public int[] countBits(int n) {
          int[] res = new int[n + 1];
          for (int i = 1; i <= n; i++) res[i] = res[i >> 1] + (i & 1);
          return res;
      }''', source=S_, optimal=True),
  ],
  ['An equivalent rule: res[i] = res[i & (i − 1)] + 1.'])
T('counting-bits', [('new C().countBits(2)', '[0,1,1]'), ('new C().countBits(5)', '[0,1,1,2,1,2]'), ('new C().countBits(0)', '[0]'), ('new C().countBits(8)', '[0,1,1,2,1,2,2,3,1]')])

res = [0] + [None] * 7; S = Steps()
S.add('res[i] = res[i >> 1] + (i & 1): reuse the answer for i without its last bit.', arr(['·' if v is None else v for v in res], label='res'))
for i in range(1, 8):
    res[i] = res[i >> 1] + (i & 1)
    S.add(f'i = {i} ({format(i, "b")}): res[{i >> 1}] + {i & 1} = {res[i]}.', arr(['·' if v is None else v for v in res], {'i': i}, marks={i: 'active', i >> 1: 'window'}, label='res'))
S.add('Done in one pass.', arr(res, marks={j: 'found' for j in range(8)}, label='res'))
save('counting-bits', 'n = 7', S)

# ---------------------------------------------------------------- Reverse Bits
P('reverse-bits', ['bit-manipulation'],
  """Reverse the bits of a 32-bit integer (bit 0 swaps with bit 31, and so on).""",
  [('n = 43261596 (00000010100101000001111010011100)', '964176192 (00111001011110000010100101000000)'), ('n = 4294967293 (as unsigned)', '3221225471')],
  ['Input is a 32-bit integer'],
  ['Bit-by-bit shift'], 'Pop the lowest bit of n and push it onto the result from the right, 32 times.',
  [
    A('Bit by bit', 'res = (res << 1) | (n & 1); n >>>= 1; repeat 32 times.', 'O(32)', 'O(1)', '''
      res = 0
      repeat 32 times: res = (res << 1) | (n & 1); n >>>= 1
      return res''', '''
      public int reverseBits(int n) {
          int res = 0;
          for (int i = 0; i < 32; i++) {
              res = (res << 1) | (n & 1);
              n >>>= 1;
          }
          return res;
      }''', source=S_),
    A('Swap halves with masks', 'Swap the two 16-bit halves, then 8-bit halves within each, then 4, 2, 1 using masks. Five steps, no loop.', 'O(1)', 'O(1)', '''
      n = (n >>> 16) | (n << 16)
      n = ((n & 0xff00ff00) >>> 8) | ((n & 0x00ff00ff) << 8)
      n = ((n & 0xf0f0f0f0) >>> 4) | ((n & 0x0f0f0f0f) << 4)
      n = ((n & 0xcccccccc) >>> 2) | ((n & 0x33333333) << 2)
      n = ((n & 0xaaaaaaaa) >>> 1) | ((n & 0x55555555) << 1)''', '''
      public int reverseBits(int n) {
          n = (n >>> 16) | (n << 16);
          n = ((n & 0xff00ff00) >>> 8) | ((n & 0x00ff00ff) << 8);
          n = ((n & 0xf0f0f0f0) >>> 4) | ((n & 0x0f0f0f0f) << 4);
          n = ((n & 0xcccccccc) >>> 2) | ((n & 0x33333333) << 2);
          n = ((n & 0xaaaaaaaa) >>> 1) | ((n & 0x55555555) << 1);
          return n;
      }''', source=S_, optimal=True),
  ],
  ['Java has no unsigned int: the result may print as negative, but the bits are right.', 'Use >>> so the sign bit is not copied in.'])
T('reverse-bits', [('new C().reverseBits(43261596)', '964176192'), ('new C().reverseBits(-3)', '-1073741825'), ('new C().reverseBits(1)', '-2147483648'), ('new C().reverseBits(0)', '0')])

n = 0b1101; S = Steps(); res = 0; w = 8
S.add('8-bit example 00001101: move bits one at a time from the right of n to the right of res.', arr(bits(n, w), label='n'), arr(bits(res, w), label='res'))
for i in range(w):
    b = n & 1; res = (res << 1) | b; n >>= 1
    if i < 4 or i == w - 1:
        S.add(f'Take bit {b} from n, shift res left and append it.', arr(bits(n, w), label='n'), arr(bits(res, w), marks={w - 1: 'active'}, label='res'))
S.add('Reversed: 10110000.', arr(bits(res, w), marks={j: 'found' for j in range(w)}, label='res'))
save('reverse-bits', '8-bit example n = 00001101', S, approach='Bit by bit')

# ---------------------------------------------------------------- Missing Number
P('missing-number', ['bit-manipulation', 'math', 'array'],
  """nums holds n distinct numbers from the range [0, n]. Return the one number in the range that is missing.""",
  [('nums = [3,0,1]', '2'), ('nums = [0,1]', '2'), ('nums = [9,6,4,2,3,5,7,0,1]', '8')],
  ['1 ≤ n ≤ 10⁴', 'All numbers distinct'],
  ['XOR (or Gauss sum)'], 'XOR all indices 0..n with all values: every present number cancels with its index, leaving the missing one.',
  [
    A('Sort', 'After sorting, the first i with nums[i] != i is missing; if none, n is missing.', 'O(n log n)', 'O(log n) sort stack', '''
      sort
      for i: if nums[i] != i: return i
      return n''', '''
      public int missingNumber(int[] nums) {
          Arrays.sort(nums);
          for (int i = 0; i < nums.length; i++) if (nums[i] != i) return i;
          return nums.length;
      }''', source=S_),
    A('Hash set', 'Put all numbers in a set; check 0..n.', 'O(n)', 'O(n)', '''
      set = nums
      for i in 0..n: if i not in set: return i''', '''
      public int missingNumber(int[] nums) {
          Set<Integer> set = new HashSet<>();
          for (int x : nums) set.add(x);
          for (int i = 0; i <= nums.length; i++) if (!set.contains(i)) return i;
          return -1;
      }''', source=S_),
    A('Gauss sum', 'Expected sum n(n + 1)/2 minus the actual sum.', 'O(n)', 'O(1)', '''
      return n*(n+1)/2 - sum(nums)''', '''
      public int missingNumber(int[] nums) {
          int n = nums.length, sum = 0;
          for (int x : nums) sum += x;
          return n * (n + 1) / 2 - sum;
      }''', source=S_),
    A('XOR indices and values', 'res = n; for each i, res ^= i ^ nums[i].', 'O(n)', 'O(1)', '''
      res = n
      for i in 0..n-1: res ^= i ^ nums[i]
      return res''', '''
      public int missingNumber(int[] nums) {
          int res = nums.length;
          for (int i = 0; i < nums.length; i++) res ^= i ^ nums[i];
          return res;
      }''', source=S_, optimal=True),
  ],
  ['The sum version can overflow for large n in other settings; XOR never does.', 'Start res at n because indices only go to n − 1.'])
T('missing-number', [('new C().missingNumber(a(3,0,1))', '2'), ('new C().missingNumber(a(0,1))', '2'), ('new C().missingNumber(a(9,6,4,2,3,5,7,0,1))', '8'), ('new C().missingNumber(a(1))', '0')])

nums = [3, 0, 1]; S = Steps(); res = 3
S.add('Start with res = n = 3, then XOR in every index and every value.', arr(nums), res=res)
for i, x in enumerate(nums):
    res ^= i ^ x
    S.add(f'res ^= index {i} ^ value {x} → {res}.', arr(nums, {'i': i}, marks={i: 'active'}), res=res)
S.add('0, 1 and 3 each appeared as both an index/n and a value and cancelled. 2 is missing.', arr(nums), res=res)
save('missing-number', 'nums = [3,0,1]', S)

# ---------------------------------------------------------------- Sum of Two Integers
P('sum-of-two-integers', ['bit-manipulation', 'math'],
  """Return a + b without using the + or − operators.""",
  [('a = 1, b = 2', '3'), ('a = 2, b = 3', '5')],
  ['−1000 ≤ a, b ≤ 1000'],
  ['XOR for sum, AND for carry'], 'a ^ b adds without carrying; (a & b) << 1 is the carry. Repeat with (sum, carry) until the carry is 0.',
  [
    A('Bit-by-bit full adder', 'Walk the 32 bit positions; at each, the output bit is a ^ b ^ carry and the next carry is the majority of the three.', 'O(32)', 'O(1)', '''
      res = 0; carry = 0
      for i in 0..31:
        x = (a >> i) & 1; y = (b >> i) & 1
        res |= (x ^ y ^ carry) << i
        carry = (x & y) | (x & carry) | (y & carry)
      return res''', '''
      public int getSum(int a, int b) {
          int res = 0, carry = 0;
          for (int i = 0; i < 32; i++) {
              int x = (a >> i) & 1, y = (b >> i) & 1;
              res |= (x ^ y ^ carry) << i;
              carry = (x & y) | (x & carry) | (y & carry);
          }
          return res;
      }''', source=S_),
    A('XOR + carry loop', 'while b != 0: carry = (a & b) << 1; a = a ^ b; b = carry.', 'O(32)', 'O(1)', '''
      while b != 0:
        carry = (a & b) << 1
        a = a ^ b
        b = carry
      return a''', '''
      public int getSum(int a, int b) {
          while (b != 0) {
              int carry = (a & b) << 1;
              a ^= b;
              b = carry;
          }
          return a;
      }''', source=S_, optimal=True),
  ],
  ['In Java the 32-bit wrap-around makes negatives work; in Python you must mask to 32 bits.'])
T('sum-of-two-integers', [('new C().getSum(1,2)', '3'), ('new C().getSum(2,3)', '5'), ('new C().getSum(-1,1)', '0'), ('new C().getSum(-12,-8)', '-20'), ('new C().getSum(1000,-999)', '1')])

a_, b_ = 2, 3; S = Steps()
S.add('a = 010, b = 011. XOR gives the sum without carries; AND shifted left gives the carries.', arr(bits(a_, 4), label='a'), arr(bits(b_, 4), label='b'))
while b_:
    c = (a_ & b_) << 1; a_ ^= b_; b_ = c
    S.add(f'a = a ^ b = {a_}, carry = (a & b) << 1 = {b_}.', arr(bits(a_, 4), label='a (partial sum)'), arr(bits(b_, 4), label='b (carry)'))
S.add(f'No carry left: the sum is {a_}.', arr(bits(a_, 4), marks={j: 'found' for j in range(4)}, label='a'), answer=a_)
save('sum-of-two-integers', 'a = 2, b = 3', S)

# ---------------------------------------------------------------- Reverse Integer
P('reverse-integer', ['math'],
  """Reverse the digits of a signed 32-bit integer. If the result overflows 32 bits, return 0. Assume you cannot store 64-bit integers.""",
  [('x = 123', '321'), ('x = -123', '-321'), ('x = 120', '21'), ('x = 1534236469', '0 (overflow)')],
  ['−2³¹ ≤ x ≤ 2³¹ − 1'],
  ['Pop and push digits with an overflow check'], 'Pop the last digit (x % 10), push it onto the result (res·10 + d). Before pushing, check that res·10 + d stays within the int range.',
  [
    A('Via a string', 'Reverse the digit string, parse it as a long, and return 0 if it is outside the int range. (Uses 64-bit, which the problem forbids.)', 'O(log x)', 'O(log x)', '''
      s = reverse(str(|x|)); v = parseLong(s) * sign
      return v in int range ? v : 0''', '''
      public int reverse(int x) {
          String s = new StringBuilder(String.valueOf(Math.abs((long) x))).reverse().toString();
          long v = Long.parseLong(s) * (x < 0 ? -1 : 1);
          return v > Integer.MAX_VALUE || v < Integer.MIN_VALUE ? 0 : (int) v;
      }''', source=S_),
    A('Pop digits with an overflow check', 'd = x % 10 (keeps x\'s sign in Java), x /= 10. If res > MAX/10 or res < MIN/10 it will overflow; return 0. Otherwise res = res·10 + d.', 'O(log x)', 'O(1)', '''
      res = 0
      while x != 0:
        d = x % 10; x /= 10
        if res > MAX/10 or res < MIN/10: return 0
        res = res * 10 + d
      return res''', '''
      public int reverse(int x) {
          int res = 0;
          while (x != 0) {
              int d = x % 10;
              x /= 10;
              if (res > Integer.MAX_VALUE / 10 || res < Integer.MIN_VALUE / 10) return 0;
              res = res * 10 + d;
          }
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Checking res against MAX/10 is enough: the last digit of a reversed in-range number can never push it over when res == MAX/10.', 'Negative numbers work digit by digit because % keeps the sign in Java.'])
T('reverse-integer', [('new C().reverse(123)', '321'), ('new C().reverse(-123)', '-321'), ('new C().reverse(120)', '21'), ('new C().reverse(1534236469)', '0'), ('new C().reverse(-2147483648)', '0'), ('new C().reverse(0)', '0')])

x = 1234; S = Steps(); res = 0
S.add('Pop the last digit of x, push it onto res.', text('x', x), text('res', res))
while x:
    d = x % 10; x //= 10; res = res * 10 + d
    S.add(f'Pop {d}: x = {x}, res = res × 10 + {d} = {res}. (Overflow check: res ≤ MAX/10 before multiplying.)', text('x', x), text('res', res))
S.add('x is 0: answer 4321.', text('res', res), answer=res)
save('reverse-integer', 'x = 1234', S)
