import os, sys, heapq
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'visuals'))
from lib import A, P, T
from vlib import Steps, arr, mp, st, text, intervals, save

S_ = 'added'

# ---------------------------------------------------------------- Insert Interval
P('insert-interval', ['intervals', 'array'],
  """intervals is sorted by start and non-overlapping. Insert newInterval so the list stays sorted and non-overlapping (merge where needed). Return the new list.""",
  [('intervals = [[1,3],[6,9]], newInterval = [2,5]', '[[1,5],[6,9]]'), ('intervals = [[1,2],[3,5],[6,7],[8,10],[12,16]], newInterval = [4,8]', '[[1,2],[3,10],[12,16]]')],
  ['0 ≤ intervals.length ≤ 10⁴', 'Sorted by start, non-overlapping'],
  ['Three-phase scan'], 'Three groups: intervals entirely before the new one, intervals overlapping it (merge into it), intervals entirely after. One pass handles all three.',
  [
    A('Append, sort, merge', 'Add newInterval to the list, sort by start, then run the standard merge.', 'O(n log n)', 'O(n)', '''
      all = intervals + [newInterval]; sort by start
      merge overlapping neighbours as in Merge Intervals''', '''
      public int[][] insert(int[][] intervals, int[] newInterval) {
          List<int[]> all = new ArrayList<>(Arrays.asList(intervals));
          all.add(newInterval);
          all.sort((a, b) -> a[0] - b[0]);
          List<int[]> res = new ArrayList<>();
          for (int[] iv : all) {
              if (!res.isEmpty() && res.get(res.size() - 1)[1] >= iv[0])
                  res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], iv[1]);
              else res.add(new int[]{iv[0], iv[1]});
          }
          return res.toArray(new int[0][]);
      }''', source=S_),
    A('Linear scan', 'Copy intervals ending before new starts; merge all that overlap (min start, max end); copy the rest.', 'O(n)', 'O(n)', '''
      i = 0
      while i < n and iv[i].end < new.start: res.add(iv[i]); i++
      while i < n and iv[i].start <= new.end:
        new = [min(starts), max(ends)]; i++
      res.add(new)
      while i < n: res.add(iv[i]); i++''', '''
      public int[][] insert(int[][] intervals, int[] newInterval) {
          List<int[]> res = new ArrayList<>();
          int i = 0, n = intervals.length;
          int start = newInterval[0], end = newInterval[1];
          while (i < n && intervals[i][1] < start) res.add(intervals[i++]);
          while (i < n && intervals[i][0] <= end) {
              start = Math.min(start, intervals[i][0]);
              end = Math.max(end, intervals[i][1]);
              i++;
          }
          res.add(new int[]{start, end});
          while (i < n) res.add(intervals[i++]);
          return res.toArray(new int[0][]);
      }''', source=S_, optimal=True),
  ],
  ['Touching counts as overlapping: [1,2] and [2,3] merge.', 'An empty input list just returns [newInterval].'])
T('insert-interval', [('new C().insert(new int[][]{{1,3},{6,9}},a(2,5))', '[[1,5],[6,9]]'), ('new C().insert(new int[][]{{1,2},{3,5},{6,7},{8,10},{12,16}},a(4,8))', '[[1,2],[3,10],[12,16]]'), ('new C().insert(new int[][]{},a(5,7))', '[[5,7]]'), ('new C().insert(new int[][]{{1,5}},a(6,8))', '[[1,5],[6,8]]'), ('new C().insert(new int[][]{{3,5}},a(1,2))', '[[1,2],[3,5]]')])

ivs = [(1, 2), (3, 5), (6, 7), (8, 10), (12, 16)]; new = [4, 8]; S = Steps()
def show(res_marks, extra=None):
    items = [(a, b, f'{a}-{b}') for a, b in ivs] + [(new[0], new[1], 'new')]
    return intervals(items, res_marks)
S.add('Insert [4,8]. Phase 1: copy intervals that end before 4.', show({5: 'active'}))
S.add('[1,2] ends before 4: copy it unchanged.', show({0: 'done', 5: 'active'}))
S.add('[3,5] overlaps [4,8]: merge → [3,8].', show({0: 'done', 1: 'window', 5: 'active'}))
S.add('[6,7] overlaps: still [3,8]. [8,10] starts at 8 ≤ 8: merge → [3,10].', show({0: 'done', 1: 'window', 2: 'window', 3: 'window', 5: 'active'}))
S.add('[12,16] starts after 10: phase 3, copy the rest.', show({0: 'done', 1: 'window', 2: 'window', 3: 'window', 4: 'done', 5: 'active'}))
S.add('Result: [[1,2],[3,10],[12,16]].', intervals([(1, 2), (3, 10), (12, 16)], {0: 'found', 1: 'found', 2: 'found'}, label='result'))
save('insert-interval', 'intervals = [[1,2],[3,5],[6,7],[8,10],[12,16]], newInterval = [4,8]', S)

# ---------------------------------------------------------------- Merge Intervals
P('merge-intervals', ['intervals', 'sorting'],
  """Given a list of intervals, merge all overlapping ones and return the non-overlapping result.""",
  [('intervals = [[1,3],[2,6],[8,10],[15,18]]', '[[1,6],[8,10],[15,18]]'), ('intervals = [[1,4],[4,5]]', '[[1,5]]')],
  ['1 ≤ intervals.length ≤ 10⁴'],
  ['Sort, then merge'], 'After sorting by start, overlapping intervals are adjacent. Each interval either extends the last merged one or starts a new one.',
  [
    A('Merge pairs until stable', 'Repeatedly look for any two overlapping intervals and replace them with their union, until none overlap.', 'O(n³)', 'O(n)', '''
      repeat:
        find i, j that overlap; if none: break
        replace them with [min start, max end]''', '''
      public int[][] merge(int[][] intervals) {
          List<int[]> list = new ArrayList<>();
          for (int[] iv : intervals) list.add(new int[]{iv[0], iv[1]});
          boolean changed = true;
          while (changed) {
              changed = false;
              outer:
              for (int i = 0; i < list.size(); i++)
                  for (int j = i + 1; j < list.size(); j++) {
                      int[] a = list.get(i), b = list.get(j);
                      if (a[0] <= b[1] && b[0] <= a[1]) {
                          a[0] = Math.min(a[0], b[0]);
                          a[1] = Math.max(a[1], b[1]);
                          list.remove(j);
                          changed = true;
                          break outer;
                      }
                  }
          }
          list.sort((a, b) -> a[0] - b[0]);
          return list.toArray(new int[0][]);
      }''', source=S_),
    A('Sweep line with a TreeMap', 'Add +1 at each start and −1 at each end (starts before ends at the same point). Sweep in order: when the running count rises from 0 a block opens, when it falls to 0 it closes.', 'O(n log n)', 'O(n)', '''
      for [s, e]: delta[s] += 1 (start events), delta[e] -= 1 (end events)
      sweep points in order, starts before ends at equal points:
        count 0 → >0: open at p;  count → 0: close at p''', '''
      public int[][] merge(int[][] intervals) {
          TreeMap<Integer, int[]> events = new TreeMap<>();
          for (int[] iv : intervals) {
              events.computeIfAbsent(iv[0], k -> new int[2])[0]++;
              events.computeIfAbsent(iv[1], k -> new int[2])[1]++;
          }
          List<int[]> res = new ArrayList<>();
          int count = 0, open = 0;
          for (Map.Entry<Integer, int[]> e : events.entrySet()) {
              int p = e.getKey();
              if (count == 0 && e.getValue()[0] > 0) open = p;
              count += e.getValue()[0];
              count -= e.getValue()[1];
              if (count == 0) res.add(new int[]{open, p});
          }
          return res.toArray(new int[0][]);
      }''', source=S_),
    A('Sort by start, then merge', 'Sort. For each interval, if it starts at or before the last merged end, extend that end; otherwise append it.', 'O(n log n)', 'O(n)', '''
      sort by start
      for iv in intervals:
        if res and res.last.end >= iv.start: res.last.end = max(res.last.end, iv.end)
        else: res.add(iv)''', '''
      public int[][] merge(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          List<int[]> res = new ArrayList<>();
          for (int[] iv : intervals) {
              if (!res.isEmpty() && res.get(res.size() - 1)[1] >= iv[0])
                  res.get(res.size() - 1)[1] = Math.max(res.get(res.size() - 1)[1], iv[1]);
              else res.add(new int[]{iv[0], iv[1]});
          }
          return res.toArray(new int[0][]);
      }''', source=S_, optimal=True),
  ],
  ['Use max for the new end: [1,10] then [2,3] must stay [1,10].'])
T('merge-intervals', [('new C().merge(new int[][]{{1,3},{2,6},{8,10},{15,18}})', '[[1,6],[8,10],[15,18]]'), ('new C().merge(new int[][]{{1,4},{4,5}})', '[[1,5]]'), ('new C().merge(new int[][]{{1,10},{2,3}})', '[[1,10]]'), ('new C().merge(new int[][]{{4,7},{1,4}})', '[[1,7]]'), ('new C().merge(new int[][]{{5,5},{1,2}})', '[[1,2],[5,5]]')])

ivs = [(1, 3), (2, 6), (8, 10), (15, 18)]; S = Steps(); res = []
S.add('Sorted by start. Walk them in order.', intervals(ivs))
for i, (a, b) in enumerate(ivs):
    if res and res[-1][1] >= a:
        res[-1][1] = max(res[-1][1], b)
        S.add(f'[{a},{b}] starts before the last merged end: extend to [{res[-1][0]},{res[-1][1]}].', intervals(ivs, {i: 'active', i - 1: 'window'}), text('merged', res))
    else:
        res.append([a, b])
        S.add(f'[{a},{b}] does not overlap: start a new block.', intervals(ivs, {i: 'active'}), text('merged', res))
S.add('Merged: [[1,6],[8,10],[15,18]].', intervals([tuple(r) for r in res], {k: 'found' for k in range(len(res))}, label='result'))
save('merge-intervals', 'intervals = [[1,3],[2,6],[8,10],[15,18]]', S)

# ---------------------------------------------------------------- Non-overlapping Intervals
P('non-overlapping-intervals', ['intervals', 'greedy', 'sorting'],
  """Return the minimum number of intervals to remove so that the rest do not overlap. Intervals that only touch ([1,2] and [2,3]) do not overlap.""",
  [('intervals = [[1,2],[2,3],[3,4],[1,3]]', '1'), ('intervals = [[1,2],[1,2],[1,2]]', '2'), ('intervals = [[1,2],[2,3]]', '0')],
  ['1 ≤ intervals.length ≤ 10⁵'],
  ['Greedy: keep the earliest end'], 'Keep as many as possible. Among overlapping intervals, the one that ends first leaves the most room for the rest, so always keep it.',
  [
    A('DP (longest chain)', 'Sort by start. dp[i] = most intervals you can keep ending with i = 1 + max dp[j] for j < i with end[j] ≤ start[i]. Answer n − max dp.', 'O(n²)', 'O(n)', '''
      sort by start; dp = [1] * n
      for i: for j < i: if iv[j].end <= iv[i].start: dp[i] = max(dp[i], dp[j] + 1)
      return n - max(dp)''', '''
      public int eraseOverlapIntervals(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          int n = intervals.length, best = 0;
          int[] dp = new int[n];
          for (int i = 0; i < n; i++) {
              dp[i] = 1;
              for (int j = 0; j < i; j++)
                  if (intervals[j][1] <= intervals[i][0]) dp[i] = Math.max(dp[i], dp[j] + 1);
              best = Math.max(best, dp[i]);
          }
          return n - best;
      }''', source=S_),
    A('Sort by start, drop the longer end', 'Sort by start. On an overlap, count a removal and keep the smaller of the two ends.', 'O(n log n)', 'O(1) extra (sort aside)', '''
      sort by start; prevEnd = iv[0].end
      for iv in rest:
        if iv.start >= prevEnd: prevEnd = iv.end
        else: removed += 1; prevEnd = min(prevEnd, iv.end)''', '''
      public int eraseOverlapIntervals(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          int removed = 0, prevEnd = intervals[0][1];
          for (int i = 1; i < intervals.length; i++) {
              if (intervals[i][0] >= prevEnd) prevEnd = intervals[i][1];
              else {
                  removed++;
                  prevEnd = Math.min(prevEnd, intervals[i][1]);
              }
          }
          return removed;
      }''', source=S_),
    A('Sort by end, keep greedily', 'Sort by end. Keep an interval if it starts at or after the last kept end; otherwise remove it.', 'O(n log n)', 'O(1) extra (sort aside)', '''
      sort by end; lastEnd = -∞; kept = 0
      for iv: if iv.start >= lastEnd: kept += 1; lastEnd = iv.end
      return n - kept''', '''
      public int eraseOverlapIntervals(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> Integer.compare(a[1], b[1]));
          int kept = 0;
          long lastEnd = Long.MIN_VALUE;
          for (int[] iv : intervals)
              if (iv[0] >= lastEnd) {
                  kept++;
                  lastEnd = iv[1];
              }
          return intervals.length - kept;
      }''', source=S_, optimal=True),
  ],
  ['Use >= so touching intervals are kept.', 'Compare with Integer.compare to avoid overflow on extreme values.'])
T('non-overlapping-intervals', [('new C().eraseOverlapIntervals(new int[][]{{1,2},{2,3},{3,4},{1,3}})', '1'), ('new C().eraseOverlapIntervals(new int[][]{{1,2},{1,2},{1,2}})', '2'), ('new C().eraseOverlapIntervals(new int[][]{{1,2},{2,3}})', '0'), ('new C().eraseOverlapIntervals(new int[][]{{1,100},{11,22},{1,11},{2,12}})', '2')])

ivs = sorted([(1, 2), (2, 3), (3, 4), (1, 3)], key=lambda x: x[1]); S = Steps(); last = -10 ** 9; kept = []
S.add('Sorted by end. Keep an interval if it starts at or after the last kept end.', intervals(ivs))
for i, (a, b) in enumerate(ivs):
    if a >= last:
        prev = last; kept.append(i); last = b
        S.add(f'[{a},{b}] starts at or after ' + ('nothing kept yet' if prev < -10 ** 8 else f'the last kept end {prev}') + ': keep it.', intervals(ivs, {**{k: 'good' for k in kept}, i: 'active'}, cursor=b))
    else:
        S.add(f'[{a},{b}] starts before the last kept end {last}: remove it.', intervals(ivs, {**{k: 'good' for k in kept}, i: 'bad'}, cursor=last))
S.add(f'Kept {len(kept)} of {len(ivs)} → remove {len(ivs) - len(kept)}.', intervals(ivs, {k: ('found' if k in kept else 'muted') for k in range(len(ivs))}), answer=len(ivs) - len(kept))
save('non-overlapping-intervals', 'intervals = [[1,2],[2,3],[3,4],[1,3]]', S)

# ---------------------------------------------------------------- Meeting Rooms
P('meeting-rooms', ['intervals', 'sorting'],
  """Given meeting time intervals [start, end], return true if one person could attend all of them (no two overlap; a meeting ending at t and another starting at t is fine).""",
  [('intervals = [[0,30],[5,10],[15,20]]', 'false'), ('intervals = [[7,10],[2,4]]', 'true')],
  ['0 ≤ intervals.length ≤ 10⁴'],
  ['Sort by start'], 'After sorting by start, any overlap must be between neighbours.',
  [
    A('Compare every pair', 'Two meetings overlap if each starts before the other ends.', 'O(n²)', 'O(1)', '''
      for i < j: if a[i].start < a[j].end and a[j].start < a[i].end: return false
      return true''', '''
      public boolean canAttendMeetings(int[][] intervals) {
          for (int i = 0; i < intervals.length; i++)
              for (int j = i + 1; j < intervals.length; j++)
                  if (intervals[i][0] < intervals[j][1] && intervals[j][0] < intervals[i][1]) return false;
          return true;
      }''', source=S_),
    A('Sort, check neighbours', 'Sort by start; fail if any meeting starts before the previous one ends.', 'O(n log n)', 'O(1) extra (sort aside)', '''
      sort by start
      for i in 1..n-1: if a[i].start < a[i-1].end: return false
      return true''', '''
      public boolean canAttendMeetings(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          for (int i = 1; i < intervals.length; i++)
              if (intervals[i][0] < intervals[i - 1][1]) return false;
          return true;
      }''', source=S_, optimal=True),
  ],
  ['Strict < : back-to-back meetings are allowed.'])
T('meeting-rooms', [('new C().canAttendMeetings(new int[][]{{0,30},{5,10},{15,20}})', 'false'), ('new C().canAttendMeetings(new int[][]{{7,10},{2,4}})', 'true'), ('new C().canAttendMeetings(new int[][]{})', 'true'), ('new C().canAttendMeetings(new int[][]{{1,5},{5,8}})', 'true')])

ivs = [(0, 30), (5, 10), (15, 20)]; S = Steps()
S.add('Sorted by start. Each meeting must start after the previous one ends.', intervals(ivs))
S.add('[5,10] starts at 5, but [0,30] ends at 30: overlap → false.', intervals(ivs, {0: 'bad', 1: 'bad'}, cursor=5), answer='false')
save('meeting-rooms', 'intervals = [[0,30],[5,10],[15,20]]', S)

# ---------------------------------------------------------------- Meeting Rooms II
P('meeting-rooms-ii', ['intervals', 'heap', 'sorting', 'two-pointers'],
  """Given meeting time intervals, return the minimum number of conference rooms required.""",
  [('intervals = [[0,30],[5,10],[15,20]]', '2'), ('intervals = [[7,10],[2,4]]', '1')],
  ['1 ≤ intervals.length ≤ 10⁴'],
  ['Chronological ordering (two pointers)'], 'Rooms needed = the maximum number of meetings running at the same moment. Sort starts and ends separately and sweep through time.',
  [
    A('Min-heap of end times', 'Sort by start. Heap holds end times of rooms in use. If the earliest-ending room is free by this start, reuse it (pop). Push this end. Answer = heap size at the end.', 'O(n log n)', 'O(n)', '''
      sort by start; heap = []
      for m in meetings:
        if heap and heap.min <= m.start: pop
        push m.end
      return len(heap)''', '''
      public int minMeetingRooms(int[][] intervals) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          PriorityQueue<Integer> ends = new PriorityQueue<>();
          for (int[] m : intervals) {
              if (!ends.isEmpty() && ends.peek() <= m[0]) ends.poll();
              ends.add(m[1]);
          }
          return ends.size();
      }''', source=S_),
    A('Sweep line with a TreeMap', '+1 at each start, −1 at each end; the largest running sum is the answer (ends sort before starts at equal times since −1 and +1 add in the same key).', 'O(n log n)', 'O(n)', '''
      delta[start] += 1; delta[end] -= 1
      running = 0; for t in sorted keys: running += delta[t]; best = max(best, running)''', '''
      public int minMeetingRooms(int[][] intervals) {
          TreeMap<Integer, Integer> delta = new TreeMap<>();
          for (int[] m : intervals) {
              delta.merge(m[0], 1, Integer::sum);
              delta.merge(m[1], -1, Integer::sum);
          }
          int running = 0, best = 0;
          for (int d : delta.values()) {
              running += d;
              best = Math.max(best, running);
          }
          return best;
      }''', source=S_),
    A('Sorted starts and ends', 'Sort starts and ends separately. Walk the starts; if the next start is before the earliest unused end, a new room is needed; otherwise a room frees up (advance the end pointer).', 'O(n log n)', 'O(n)', '''
      starts = sorted starts; ends = sorted ends; e = 0; rooms = 0
      for s in starts:
        if s < ends[e]: rooms += 1
        else: e += 1
      return rooms''', '''
      public int minMeetingRooms(int[][] intervals) {
          int n = intervals.length;
          int[] starts = new int[n], ends = new int[n];
          for (int i = 0; i < n; i++) {
              starts[i] = intervals[i][0];
              ends[i] = intervals[i][1];
          }
          Arrays.sort(starts);
          Arrays.sort(ends);
          int rooms = 0, e = 0;
          for (int s : starts) {
              if (s < ends[e]) rooms++;
              else e++;
          }
          return rooms;
      }''', source=S_, optimal=True),
  ],
  ['A meeting ending at t frees its room for one starting at t (use < for "still busy").'])
T('meeting-rooms-ii', [('new C().minMeetingRooms(new int[][]{{0,30},{5,10},{15,20}})', '2'), ('new C().minMeetingRooms(new int[][]{{7,10},{2,4}})', '1'), ('new C().minMeetingRooms(new int[][]{{1,5},{5,10},{10,15}})', '1'), ('new C().minMeetingRooms(new int[][]{{1,10},{2,9},{3,8},{4,7}})', '4')])

ivs = [(0, 30), (5, 10), (15, 20)]; S = Steps()
starts = sorted(a for a, b in ivs); ends = sorted(b for a, b in ivs); e = 0; rooms = 0
S.add('Sort start times and end times separately.', intervals(ivs), arr(starts, label='starts'), arr(ends, label='ends'), rooms=0)
for i, s in enumerate(starts):
    if s < ends[e]:
        rooms += 1; msg = f'Start {s} < earliest end {ends[e]}: every room is busy, open a new one.'
    else:
        msg = f'Start {s} ≥ end {ends[e]}: that room is free, reuse it.'; e += 1
    S.add(msg, intervals(ivs, {i: 'active'}, cursor=s), arr(starts, {'s': i}, marks={i: 'active'}, label='starts'), arr(ends, {'e': min(e, 2)}, label='ends'), rooms=rooms)
S.add(f'Rooms needed: {rooms}.', intervals(ivs, {0: 'found', 1: 'found', 2: 'found'}), rooms=rooms)
save('meeting-rooms-ii', 'intervals = [[0,30],[5,10],[15,20]]', S)

# ---------------------------------------------------------------- Minimum Interval to Include Each Query
P('minimum-interval-to-include-each-query', ['intervals', 'heap', 'sorting'],
  """intervals[i] = [left, right] has size right − left + 1. For each query q, return the size of the smallest interval with left ≤ q ≤ right, or −1 if none contains it.""",
  [('intervals = [[1,4],[2,4],[3,6],[4,4]], queries = [2,3,4,5]', '[3,3,1,4]'), ('intervals = [[2,3],[2,5],[1,8],[20,25]], queries = [2,19,5,22]', '[2,-1,4,6]')],
  ['1 ≤ intervals.length, queries.length ≤ 10⁵'],
  ['Sort + min-heap (offline queries)'], 'Answer queries in increasing order. Push every interval that has started (left ≤ q) into a heap keyed by size; pop the ones that already ended (right < q). The heap top is the answer.',
  [
    A('Check every interval per query', 'For each query, scan all intervals.', 'O(n · q)', 'O(1) extra', '''
      for q: best = ∞
        for [l, r]: if l <= q <= r: best = min(best, r - l + 1)
        ans = best or -1''', '''
      public int[] minInterval(int[][] intervals, int[] queries) {
          int[] res = new int[queries.length];
          for (int k = 0; k < queries.length; k++) {
              int q = queries[k], best = Integer.MAX_VALUE;
              for (int[] iv : intervals)
                  if (iv[0] <= q && q <= iv[1]) best = Math.min(best, iv[1] - iv[0] + 1);
              res[k] = best == Integer.MAX_VALUE ? -1 : best;
          }
          return res;
      }''', source=S_),
    A('Sort both + min-heap', 'Sort intervals by left and query indices by value. For each query: push intervals with left ≤ q as (size, right); pop while top.right < q; answer = top.size or −1.', 'O(n log n + q log q)', 'O(n + q)', '''
      sort intervals by left; order = query indices sorted by value; i = 0
      for idx in order: q = queries[idx]
        while i < n and iv[i].left <= q: push (size, right); i++
        while heap and heap.top.right < q: pop
        res[idx] = heap ? heap.top.size : -1''', '''
      public int[] minInterval(int[][] intervals, int[] queries) {
          Arrays.sort(intervals, (a, b) -> a[0] - b[0]);
          Integer[] order = new Integer[queries.length];
          for (int k = 0; k < order.length; k++) order[k] = k;
          Arrays.sort(order, (a, b) -> queries[a] - queries[b]);
          PriorityQueue<int[]> heap = new PriorityQueue<>((a, b) -> a[0] - b[0]);
          int[] res = new int[queries.length];
          int i = 0;
          for (int idx : order) {
              int q = queries[idx];
              while (i < intervals.length && intervals[i][0] <= q) {
                  heap.add(new int[]{intervals[i][1] - intervals[i][0] + 1, intervals[i][1]});
                  i++;
              }
              while (!heap.isEmpty() && heap.peek()[1] < q) heap.poll();
              res[idx] = heap.isEmpty() ? -1 : heap.peek()[0];
          }
          return res;
      }''', source=S_, optimal=True),
  ],
  ['Answer in the ORIGINAL query order: sort query indices, not the queries themselves.', 'Lazy removal is safe: an interval ending before q also ends before every later (larger) query.'])
T('minimum-interval-to-include-each-query', [('new C().minInterval(new int[][]{{1,4},{2,4},{3,6},{4,4}},a(2,3,4,5))', '[3,3,1,4]'), ('new C().minInterval(new int[][]{{2,3},{2,5},{1,8},{20,25}},a(2,19,5,22))', '[2,-1,4,6]'), ('new C().minInterval(new int[][]{{1,1}},a(2,1))', '[-1,1]')])

ivs = [(1, 4), (2, 4), (3, 6), (4, 4)]; qs = [2, 3, 4, 5]; S = Steps(); heap = []; i = 0; res = []
S.add('Sorted by left. Answer queries in increasing order with a min-heap of (size, right).', intervals(ivs), arr(qs, label='queries'))
for k, q in enumerate(qs):
    added = []
    while i < 4 and ivs[i][0] <= q:
        heapq.heappush(heap, (ivs[i][1] - ivs[i][0] + 1, ivs[i][1], i)); added.append(i); i += 1
    popped = []
    while heap and heap[0][1] < q: popped.append(heapq.heappop(heap)[2])
    ans = heap[0][0] if heap else -1; res.append(ans)
    S.add(f'q = {q}: push {["[%d,%d]" % ivs[j] for j in added] or "nothing"}' + (f', drop ended {["[%d,%d]" % ivs[j] for j in popped]}' if popped else '') + f'. Smallest containing = {ans}.', intervals(ivs, {**{h[2]: 'window' for h in heap}, **({heap[0][2]: 'active'} if heap else {}), **{j: 'muted' for j in popped}}, cursor=q), st('heap (size, right)', [f'({a},{b})' for a, b, _ in sorted(heap)]), text('answers', res))
S.add(f'Answers: {res}.', intervals(ivs), text('answers', res))
save('minimum-interval-to-include-each-query', 'intervals = [[1,4],[2,4],[3,6],[4,4]], queries = [2,3,4,5]', S)
