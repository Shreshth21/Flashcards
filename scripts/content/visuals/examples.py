"""Static example diagrams shown under the problem statement.

Each one draws the FIRST example's input (a tree, list, graph, grid or set of
intervals) so the question is easy to picture. When the expected output is
itself a list or a tree (reverse a list, invert a tree), it is drawn too, as
LeetCode does; otherwise the answer is never shown.
Run: python3 scripts/content/visuals/examples.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from vlib import ROOT, chain, graph, grid, intervals, lst, text, tree, tree_from_level  # noqa: E402

count = 0


def save_example(slug, panels, caption=None):
    global count
    path = os.path.join(ROOT, slug + '.json')
    data = json.load(open(path))
    data['exampleDiagram'] = {**({'caption': caption} if caption else {}), 'panels': [p for p in panels if p]}
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    count += 1


def t(vals, label=None, marks=None):
    nodes, root = tree_from_level(vals)
    m = None
    if marks:
        m = {k: mk for k, v in nodes.items() for val, mk in marks.items() if v['val'] == val}
    return tree(nodes, root, marks=m, label=label)


def l(vals, label=None, prefix='n', pointers=None, cycle_to=None):
    nodes = chain(vals, prefix)
    if cycle_to is not None:
        last = f'{prefix}{len(vals) - 1}'
        nodes[last] = (nodes[last][0], f'{prefix}{cycle_to}')
    return lst(nodes, label=label, pointers=pointers)


def circle(ids, r=1.6, start=-math.pi / 2, labels=None):
    out = {}
    for i, n in enumerate(ids):
        a = start + 2 * math.pi * i / len(ids)
        out[n] = (str(labels[n] if labels else n), round(r + r * math.cos(a), 2), round(r + r * math.sin(a), 2))
    return out


def rows(strs):
    return [list(s) for s in strs]


# ---------------------------------------------------------------- Linked lists
save_example('reverse-linked-list', [l([1, 2, 3, 4, 5], 'head'), l([5, 4, 3, 2, 1], 'output', 'o')])
save_example('merge-two-sorted-lists', [l([1, 2, 4], 'list1', 'a'), l([1, 3, 4], 'list2', 'b'), l([1, 1, 2, 3, 4, 4], 'output', 'o')])
save_example('reorder-list', [l([1, 2, 3, 4], 'head'), l([1, 4, 2, 3], 'output', 'o')])
save_example('remove-nth-node-from-end-of-list', [l([1, 2, 3, 4, 5], 'head'), l([1, 2, 3, 5], 'output', 'o')], 'n = 2: remove the 2nd node from the end.')
save_example('copy-list-with-random-pointer', [l([7, 13, 11, 10, 1], 'next pointers'), text('random pointers', '7→∅   13→7   11→1   10→11   1→7')])
save_example('add-two-numbers', [l([2, 4, 3], 'l1 (342, digits reversed)', 'a'), l([5, 6, 4], 'l2 (465, digits reversed)', 'b'), l([7, 0, 8], 'output (807, digits reversed)', 'o')])
save_example('linked-list-cycle', [l([3, 2, 0, -4], 'head', cycle_to=1)], 'The last node (−4) points back to the node holding 2.')
save_example('merge-k-sorted-lists', [l([1, 4, 5], 'lists[0]', 'a'), l([1, 3, 4], 'lists[1]', 'b'), l([2, 6], 'lists[2]', 'c'), l([1, 1, 2, 3, 4, 4, 5, 6], 'output', 'o')])
save_example('reverse-nodes-in-k-group', [l([1, 2, 3, 4, 5], 'head'), l([2, 1, 4, 3, 5], 'output', 'o')], 'k = 2')

# ---------------------------------------------------------------- Trees
N = None
save_example('invert-binary-tree', [t([4, 2, 7, 1, 3, 6, 9], 'root'), t([4, 7, 2, 9, 6, 3, 1], 'output')])
save_example('maximum-depth-of-binary-tree', [t([3, 9, 20, N, N, 15, 7], 'root')])
save_example('diameter-of-binary-tree', [t([1, 2, 3, 4, 5], 'root')])
save_example('balanced-binary-tree', [t([3, 9, 20, N, N, 15, 7], 'root')])
save_example('same-tree', [t([1, 2, 3], 'p'), t([1, 2, 3], 'q')])
save_example('subtree-of-another-tree', [t([3, 4, 5, 1, 2], 'root'), t([4, 1, 2], 'subRoot')])
save_example('lowest-common-ancestor-of-a-binary-search-tree', [t([6, 2, 8, 0, 4, 7, 9, N, N, 3, 5], 'root', {2: 'active', 8: 'active'})], 'p = 2 and q = 8 are highlighted.')
save_example('binary-tree-level-order-traversal', [t([3, 9, 20, N, N, 15, 7], 'root')])
save_example('binary-tree-right-side-view', [t([1, 2, 3, N, 5, N, 4], 'root')])
save_example('count-good-nodes-in-binary-tree', [t([3, 1, 4, 3, N, 1, 5], 'root')])
save_example('validate-binary-search-tree', [t([2, 1, 3], 'root')])
save_example('kth-smallest-element-in-a-bst', [t([3, 1, 4, N, 2], 'root')], 'k = 1')
save_example('construct-binary-tree-from-preorder-and-inorder-traversal',
             [text('preorder', '[3,9,20,15,7]'), text('inorder', '[9,3,15,20,7]'), t([3, 9, 20, N, N, 15, 7], 'the tree they describe')])
save_example('binary-tree-maximum-path-sum', [t([1, 2, 3], 'root')])
save_example('serialize-and-deserialize-binary-tree', [t([1, 2, 3, N, N, 4, 5], 'root')])

# ---------------------------------------------------------------- Grids and matrices
board = rows(['oaan', 'etae', 'ihkr', 'iflv'])
save_example('word-search-ii', [grid(board, label='board')], 'words = ["oath","pea","eat","rain"]')
save_example('word-search', [grid(rows(['ABCE', 'SFCS', 'ADEE']), label='board')], 'word = "ABCCED"')
sudoku = [
    '53..7....', '6..195...', '.98....6.', '8...6...3', '4..8.3..1', '7...2...6', '.6....28.', '...419..5', '....8..79',
]
save_example('valid-sudoku', [grid([[c if c != '.' else '' for c in r] for r in sudoku], label='board')], 'Blank cells are empty.')
save_example('search-a-2d-matrix', [grid([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], label='matrix')], 'target = 3')
isl = ['11110', '11010', '11000', '00000']
save_example('number-of-islands', [grid(rows(isl), {(r, c): 'window' for r in range(4) for c in range(5) if isl[r][c] == '1'}, 'grid (land highlighted)')])
ma = [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [1, 1, 0, 0, 0]]
save_example('max-area-of-island', [grid(ma, {(r, c): 'window' for r in range(4) for c in range(5) if ma[r][c]}, 'grid (land highlighted)')])
save_example('pacific-atlantic-water-flow', [grid([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]], label='heights')],
             'Pacific touches the top and left edges; Atlantic the bottom and right.')
sr = ['XXXX', 'XOOX', 'XXOX', 'XOXX']
save_example('surrounded-regions', [grid(rows(sr), {(r, c): 'window' for r in range(4) for c in range(4) if sr[r][c] == 'O'}, 'board')])
ro = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]
save_example('rotting-oranges', [grid(ro, {(r, c): ('bad' if ro[r][c] == 2 else 'good') for r in range(3) for c in range(3) if ro[r][c]}, 'grid')],
             '2 = rotten, 1 = fresh, 0 = empty.')
I = 'INF'
wg = [[I, -1, 0, I], [I, I, I, -1], [I, -1, I, -1], [0, -1, I, I]]
save_example('walls-and-gates', [grid(wg, {(r, c): ('muted' if wg[r][c] == -1 else 'good') for r in range(4) for c in range(4) if wg[r][c] in (-1, 0)}, 'rooms')],
             '−1 = wall, 0 = gate, INF = empty room.')
save_example('swim-in-rising-water', [grid([[0, 2], [1, 3]], label='grid (elevations)')], 'Start top-left, finish bottom-right.')
save_example('longest-increasing-path-in-a-matrix', [grid([[9, 9, 4], [6, 6, 8], [2, 1, 1]], label='matrix')])
save_example('rotate-image', [grid([[1, 2, 3], [4, 5, 6], [7, 8, 9]], label='matrix')])
save_example('spiral-matrix', [grid([[1, 2, 3], [4, 5, 6], [7, 8, 9]], label='matrix')])
save_example('set-matrix-zeroes', [grid([[1, 1, 1], [1, 0, 1], [1, 1, 1]], {(1, 1): 'bad'}, 'matrix')])
up = [['' for _ in range(7)] for _ in range(3)]
up[0][0], up[2][6] = 'S', 'F'
save_example('unique-paths', [grid(up, {(0, 0): 'active', (2, 6): 'found'}, '3 × 7 grid')], 'Move only right or down from S to F.')

# ---------------------------------------------------------------- Graphs
save_example('clone-graph', [graph({1: ('1', 0, 0), 2: ('2', 2, 0), 3: ('3', 2, 2), 4: ('4', 0, 2)}, [(1, 2), (2, 3), (3, 4), (4, 1)], label='adjList')])
save_example('course-schedule', [graph({0: ('0', 0, 0), 1: ('1', 2, 0)}, [(0, 1)], directed=True, label='prerequisites (take 0 before 1)')])
save_example('course-schedule-ii', [graph({0: ('0', 0, 0), 1: ('1', 2, 0)}, [(0, 1)], directed=True, label='prerequisites (take 0 before 1)')])
save_example('redundant-connection', [graph({1: ('1', 1, 0), 2: ('2', 0, 1.7), 3: ('3', 2, 1.7)}, [(1, 2), (1, 3), (2, 3)], label='edges')])
save_example('number-of-connected-components-in-an-undirected-graph',
             [graph({0: ('0', 0, 0), 1: ('1', 1.5, 0), 2: ('2', 0.75, 1.3), 3: ('3', 3.2, 0), 4: ('4', 3.2, 1.3)}, [(0, 1), (1, 2), (3, 4)], label='n = 5')])
save_example('graph-valid-tree',
             [graph({0: ('0', 1.5, 0), 1: ('1', 0, 1.3), 2: ('2', 1.5, 1.3), 3: ('3', 3, 1.3), 4: ('4', 0, 2.6)}, [(0, 1), (0, 2), (0, 3), (1, 4)], label='n = 5')])
save_example('reconstruct-itinerary',
             [graph({'JFK': ('JFK', 0, 0), 'MUC': ('MUC', 2, 0), 'LHR': ('LHR', 4, 0), 'SFO': ('SFO', 4, 1.6), 'SJC': ('SJC', 2, 1.6)},
                    [('JFK', 'MUC'), ('MUC', 'LHR'), ('LHR', 'SFO'), ('SFO', 'SJC')], directed=True, label='tickets')], 'Start at JFK.')
pts = [(0, 0), (2, 2), (3, 10), (5, 2), (7, 0)]
save_example('min-cost-to-connect-all-points',
             [graph({i: (f'({x},{y})', x / 1.6, -y / 2.2) for i, (x, y) in enumerate(pts)}, [], label='points')], 'Cost of an edge = |x1 − x2| + |y1 − y2|.')
save_example('network-delay-time',
             [graph({1: ('1', 0, 0), 2: ('2', 1.5, 0), 3: ('3', 3, 0), 4: ('4', 4.5, 0)}, [(2, 1, 1), (2, 3, 1), (3, 4, 1)], directed=True, label='times')],
             'Signal starts at node k = 2.')
save_example('cheapest-flights-within-k-stops',
             [graph({0: ('0', 0, 0), 1: ('1', 2, -1), 2: ('2', 2, 1), 3: ('3', 4, 0)}, [(0, 1, 100), (1, 2, 100), (2, 0, 100), (1, 3, 600), (2, 3, 200)], directed=True, label='flights')],
             'src = 0, dst = 3, k = 1 stop.')

# ---------------------------------------------------------------- Intervals
save_example('insert-interval', [intervals([(1, 3), (6, 9), (2, 5, 'new')], {2: 'active'}, label='intervals + newInterval')])
save_example('merge-intervals', [intervals([(1, 3), (2, 6), (8, 10), (15, 18)], label='intervals')])
save_example('non-overlapping-intervals', [intervals([(1, 2), (2, 3), (3, 4), (1, 3)], label='intervals')])
save_example('meeting-rooms', [intervals([(0, 30), (5, 10), (15, 20)], label='meetings')])
save_example('meeting-rooms-ii', [intervals([(0, 30), (5, 10), (15, 20)], label='meetings')])
save_example('minimum-interval-to-include-each-query', [intervals([(1, 4), (2, 4), (3, 6), (4, 4)], label='intervals')], 'queries = [2,3,4,5]')

print(f'{count} example diagrams written')
