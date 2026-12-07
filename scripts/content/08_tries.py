from lib import A, P

S = 'added'

P('implement-trie-prefix-tree', ['trie', 'design', 'string'],
  """Implement a trie with insert(word), search(word) (is the exact word stored?) and startsWith(prefix) (is any stored word starting with prefix?).""",
  [('insert("apple"); search("apple"); search("app"); startsWith("app"); insert("app"); search("app")', 'true, false, true, true')],
  ['1 ≤ word.length ≤ 2000', 'Lowercase English letters', 'At most 3·10⁴ calls'],
  ['Trie'], 'Each node has up to 26 children and an end-of-word flag. Walking a word char by char either follows existing children or creates them.',
  [
    A('HashSet of words and prefixes', 'Store every word in one set and every prefix of every word in another.', 'insert O(L²), lookups O(L)', 'O(total L²)', '''
      insert(w): words.add(w); for i in 1..len(w): prefixes.add(w[0..i])
      search(w): w in words
      startsWith(p): p in prefixes''', '''
      class Trie {
          private final Set<String> words = new HashSet<>(), prefixes = new HashSet<>();

          public void insert(String w) {
              words.add(w);
              for (int i = 1; i <= w.length(); i++) prefixes.add(w.substring(0, i));
          }
          public boolean search(String w) { return words.contains(w); }
          public boolean startsWith(String p) { return prefixes.contains(p); }
      }''', source=S),
    A('Trie nodes with HashMap children', 'Same trie, but each node keeps a Map<Character, Node>. Uses less memory when the alphabet is large or sparse; slightly slower than an array.', 'O(L) per op', 'O(total chars)', '''
      node = { children: map char -> node, end: bool }
      insert/search/startsWith walk the map exactly like the array version''', '''
      class Trie {
          private static class Node {
              Map<Character, Node> child = new HashMap<>();
              boolean end;
          }

          private final Node root = new Node();

          public void insert(String word) {
              Node n = root;
              for (char c : word.toCharArray()) n = n.child.computeIfAbsent(c, k -> new Node());
              n.end = true;
          }

          public boolean search(String word) {
              Node n = find(word);
              return n != null && n.end;
          }

          public boolean startsWith(String prefix) {
              return find(prefix) != null;
          }

          private Node find(String s) {
              Node n = root;
              for (char c : s.toCharArray()) {
                  n = n.child.get(c);
                  if (n == null) return null;
              }
              return n;
          }
      }''', source=S),
    A('Trie nodes with child arrays', 'Node = children[26] + isEnd. insert creates missing nodes and marks the last; search needs the path AND isEnd; startsWith needs only the path.', 'O(L) per op', 'O(total chars · 26)', '''
      insert(w): node = root; for c in w: node = node.child[c] (create if missing); node.end = true
      find(s): node = root; for c in s: node = node.child[c]; if null: return null
      search(w): n = find(w); return n != null and n.end
      startsWith(p): return find(p) != null''', '''
      class Trie {
          private static class Node {
              Node[] child = new Node[26];
              boolean end;
          }

          private final Node root = new Node();

          public void insert(String word) {
              Node n = root;
              for (char c : word.toCharArray()) {
                  if (n.child[c - 'a'] == null) n.child[c - 'a'] = new Node();
                  n = n.child[c - 'a'];
              }
              n.end = true;
          }

          public boolean search(String word) {
              Node n = find(word);
              return n != null && n.end;
          }

          public boolean startsWith(String prefix) {
              return find(prefix) != null;
          }

          private Node find(String s) {
              Node n = root;
              for (char c : s.toCharArray()) {
                  n = n.child[c - 'a'];
                  if (n == null) return null;
              }
              return n;
          }
      }''', source=S, optimal=True),
  ],
  ['search must check the end flag: "app" is a prefix of "apple" but not a stored word until inserted.'])

P('design-add-and-search-words-data-structure', ['trie', 'design', 'dfs'],
  """Design a structure with addWord(word) and search(word), where search may contain '.' that matches any single letter.""",
  [('addWord("bad"), addWord("dad"), addWord("mad"); search("pad"), search("bad"), search(".ad"), search("b..")', 'false, true, true, true')],
  ['1 ≤ word.length ≤ 25', 'search words have at most 2 dots', 'Lowercase letters and "."'],
  ['Trie', 'DFS'], 'Store words in a trie. A normal letter follows one child; a "." branches into every existing child via DFS.',
  [
    A('List of words', 'Keep all words; for search, compare against each word of the same length, letting "." match anything.', 'add O(1), search O(n · L)', 'O(total chars)', '''
      search(p): for w in words: if len(w) == len(p) and all chars match or p[i] == '.': return true''', '''
      class WordDictionary {
          private final List<String> words = new ArrayList<>();

          public void addWord(String w) { words.add(w); }

          public boolean search(String p) {
              outer:
              for (String w : words) {
                  if (w.length() != p.length()) continue;
                  for (int i = 0; i < p.length(); i++)
                      if (p.charAt(i) != '.' && p.charAt(i) != w.charAt(i)) continue outer;
                  return true;
              }
              return false;
          }
      }''', source=S),
    A('Trie + DFS on dots', 'addWord is a normal trie insert. search(i, node): at the end return node.end; for "." try every non-null child; for a letter follow that child.', 'add O(L), search O(26^dots · L)', 'O(total chars · 26)', '''
      dfs(i, node):
        if i == len(word): return node.end
        c = word[i]
        if c == '.':
          for child in node.children: if child and dfs(i+1, child): return true
          return false
        return node.child[c] != null and dfs(i+1, node.child[c])''', '''
      class WordDictionary {
          private static class Node {
              Node[] child = new Node[26];
              boolean end;
          }

          private final Node root = new Node();

          public void addWord(String word) {
              Node n = root;
              for (char c : word.toCharArray()) {
                  if (n.child[c - 'a'] == null) n.child[c - 'a'] = new Node();
                  n = n.child[c - 'a'];
              }
              n.end = true;
          }

          public boolean search(String word) {
              return dfs(word, 0, root);
          }

          private boolean dfs(String w, int i, Node n) {
              if (i == w.length()) return n.end;
              char c = w.charAt(i);
              if (c == '.') {
                  for (Node ch : n.child) if (ch != null && dfs(w, i + 1, ch)) return true;
                  return false;
              }
              Node next = n.child[c - 'a'];
              return next != null && dfs(w, i + 1, next);
          }
      }''', source=S, optimal=True),
  ],
  ['At the end of the pattern, return the end flag, not just true.'])

P('word-search-ii', ['trie', 'backtracking', 'dfs', 'matrix'],
  """Given an m×n board of letters and a list of words, return every word that can be formed by a path of horizontally or vertically adjacent cells, using each cell at most once per word.""",
  [('board = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]], words = ["oath","pea","eat","rain"]', '["eat","oath"]')],
  ['1 ≤ m, n ≤ 12', '1 ≤ words.length ≤ 3·10⁴', 'Words up to length 10, all unique'],
  ['Trie', 'Backtracking'], 'Put all words in a trie and DFS the board once from every cell, walking the trie alongside. Any path that leaves the trie stops immediately, so all words are searched together.',
  [
    A('Word Search for each word', 'Run the single-word backtracking search (Word Search I) for every word.', 'O(W · m·n · 4^L)', 'O(L)', '''
      for word in words:
        if exists(board, word): res.add(word)''', '''
      public List<String> findWords(char[][] board, String[] words) {
          List<String> res = new ArrayList<>();
          for (String w : words) {
              boolean found = false;
              for (int r = 0; r < board.length && !found; r++)
                  for (int c = 0; c < board[0].length && !found; c++)
                      found = dfs(board, w, 0, r, c);
              if (found) res.add(w);
          }
          return res;
      }

      private boolean dfs(char[][] b, String w, int i, int r, int c) {
          if (i == w.length()) return true;
          if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] != w.charAt(i)) return false;
          char t = b[r][c];
          b[r][c] = '#';
          boolean ok = dfs(b, w, i + 1, r + 1, c) || dfs(b, w, i + 1, r - 1, c)
                    || dfs(b, w, i + 1, r, c + 1) || dfs(b, w, i + 1, r, c - 1);
          b[r][c] = t;
          return ok;
      }''', source=S),
    A('Trie + backtracking', 'Build a trie storing the full word at its end node. DFS from each cell: follow the child for the cell\'s letter, mark the cell visited, collect node.word when present (then clear it to avoid duplicates), recurse in 4 directions, unmark.', 'O(m·n · 4 · 3^(L−1))', 'O(total chars)', '''
      build trie; node.word = word at its last node
      for each cell (r, c): dfs(r, c, root)
      dfs(r, c, parent):
        ch = board[r][c]; node = parent.child[ch]; if null: return
        if node.word: res.add(node.word); node.word = null
        board[r][c] = '#'
        for each neighbour in bounds and not '#': dfs(neighbour, node)
        board[r][c] = ch''', '''
      private static class Node {
          Node[] child = new Node[26];
          String word;
      }

      public List<String> findWords(char[][] board, String[] words) {
          Node root = new Node();
          for (String w : words) {
              Node n = root;
              for (char ch : w.toCharArray()) {
                  if (n.child[ch - 'a'] == null) n.child[ch - 'a'] = new Node();
                  n = n.child[ch - 'a'];
              }
              n.word = w;
          }
          List<String> res = new ArrayList<>();
          for (int r = 0; r < board.length; r++)
              for (int c = 0; c < board[0].length; c++)
                  dfs(board, r, c, root, res);
          return res;
      }

      private void dfs(char[][] b, int r, int c, Node parent, List<String> res) {
          if (r < 0 || c < 0 || r >= b.length || c >= b[0].length || b[r][c] == '#') return;
          char ch = b[r][c];
          Node n = parent.child[ch - 'a'];
          if (n == null) return;
          if (n.word != null) {
              res.add(n.word);
              n.word = null;
          }
          b[r][c] = '#';
          dfs(b, r + 1, c, n, res);
          dfs(b, r - 1, c, n, res);
          dfs(b, r, c + 1, n, res);
          dfs(b, r, c - 1, n, res);
          b[r][c] = ch;
      }''', source=S, optimal=True),
  ],
  ['Clear node.word after adding it, or the same word is added from several paths.', 'Restore the cell after recursion (backtrack).', 'Optional pruning: remove leaf trie nodes once their word is found.'])
