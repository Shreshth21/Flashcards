import java.util.*;

/** Shared types and helpers for running content solutions against example tests. */
class ListNode {
    int val; ListNode next;
    ListNode() {}
    ListNode(int v) { val = v; }
    ListNode(int v, ListNode n) { val = v; next = n; }
}

class TreeNode {
    int val; TreeNode left, right;
    TreeNode() {}
    TreeNode(int v) { val = v; }
    TreeNode(int v, TreeNode l, TreeNode r) { val = v; left = l; right = r; }
}

/** LeetCode reuses the name Node: random-pointer lists (next/random) and graphs (neighbors). */
class Node {
    public int val; public Node next, random; public List<Node> neighbors = new ArrayList<>();
    public Node() {}
    public Node(int v) { val = v; }
    public Node(int v, ArrayList<Node> n) { val = v; neighbors = n; }
}

class H {
    static int[] a(int... v) { return v; }
    static String[] sa(String... v) { return v; }
    static char[][] cg(String... rows) { char[][] g = new char[rows.length][]; for (int i = 0; i < rows.length; i++) g[i] = rows[i].toCharArray(); return g; }
    static List<Integer> li(int... v) { List<Integer> l = new ArrayList<>(); for (int x : v) l.add(x); return l; }
    static List<String> ls(String... v) { return new ArrayList<>(Arrays.asList(v)); }
    static List<List<String>> lls(String[]... v) { List<List<String>> l = new ArrayList<>(); for (String[] x : v) l.add(new ArrayList<>(Arrays.asList(x))); return l; }

    static ListNode ll(int... v) { ListNode d = new ListNode(0), t = d; for (int x : v) { t.next = new ListNode(x); t = t.next; } return d.next; }

    static TreeNode tr(Integer... v) {
        if (v.length == 0 || v[0] == null) return null;
        TreeNode root = new TreeNode(v[0]);
        Deque<TreeNode> q = new ArrayDeque<>(); q.add(root);
        int i = 1;
        while (!q.isEmpty() && i < v.length) {
            TreeNode n = q.poll();
            if (i < v.length && v[i] != null) { n.left = new TreeNode(v[i]); q.add(n.left); } i++;
            if (i < v.length && v[i] != null) { n.right = new TreeNode(v[i]); q.add(n.right); } i++;
        }
        return root;
    }

    static TreeNode find(TreeNode r, int val) {
        if (r == null) return null;
        if (r.val == val) return r;
        TreeNode x = find(r.left, val);
        return x != null ? x : find(r.right, val);
    }

    /** Random-pointer list from [[val, randomIndex or -1], ...]. */
    static Node rl(int[][] p) {
        Node[] ns = new Node[p.length];
        for (int i = 0; i < p.length; i++) ns[i] = new Node(p[i][0]);
        for (int i = 0; i < p.length; i++) { if (i + 1 < p.length) ns[i].next = ns[i + 1]; if (p[i][1] >= 0) ns[i].random = ns[p[i][1]]; }
        return p.length == 0 ? null : ns[0];
    }

    /** Undirected graph (1-indexed vals) from an adjacency list. */
    static Node graph(int[][] adj) {
        if (adj.length == 0) return null;
        Node[] ns = new Node[adj.length];
        for (int i = 0; i < adj.length; i++) ns[i] = new Node(i + 1);
        for (int i = 0; i < adj.length; i++) for (int j : adj[i]) ns[i].neighbors.add(ns[j - 1]);
        return ns[0];
    }

    static String graphStr(Node n) {
        if (n == null) return "[]";
        Map<Integer, Node> seen = new TreeMap<>(); Deque<Node> q = new ArrayDeque<>(); q.add(n); seen.put(n.val, n);
        while (!q.isEmpty()) { Node x = q.poll(); for (Node y : x.neighbors) if (!seen.containsKey(y.val)) { seen.put(y.val, y); q.add(y); } }
        List<String> out = new ArrayList<>();
        for (Node x : seen.values()) { List<Integer> nb = new ArrayList<>(); for (Node y : x.neighbors) nb.add(y.val); out.add(nb.toString().replace(" ", "")); }
        return "[" + String.join(",", out) + "]";
    }

    static String s(Object o) {
        if (o == null) return "null";
        if (o instanceof int[] x) { List<String> p = new ArrayList<>(); for (int v : x) p.add(String.valueOf(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof long[] x) { List<String> p = new ArrayList<>(); for (long v : x) p.add(String.valueOf(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof double[] x) { List<String> p = new ArrayList<>(); for (double v : x) p.add(s(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof boolean[] x) { List<String> p = new ArrayList<>(); for (boolean v : x) p.add(String.valueOf(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof char[] x) return new String(x);
        if (o instanceof Object[] x) { List<String> p = new ArrayList<>(); for (Object v : x) p.add(s(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof Collection<?> c) { List<String> p = new ArrayList<>(); for (Object v : c) p.add(s(v)); return "[" + String.join(",", p) + "]"; }
        if (o instanceof Double d) { double v = d; if (Math.abs(v - Math.round(v)) < 1e-9) return Math.round(v) + ".0"; return String.format("%.5f", v).replaceAll("0+$", ""); }
        if (o instanceof ListNode l) { List<String> p = new ArrayList<>(); int guard = 0; while (l != null && guard++ < 10000) { p.add(String.valueOf(l.val)); l = l.next; } return "[" + String.join(",", p) + "]"; }
        if (o instanceof TreeNode t) {
            List<String> p = new ArrayList<>(); Deque<TreeNode> q = new LinkedList<>(); q.add(t);
            while (!q.isEmpty()) { TreeNode n = q.poll(); if (n == null) { p.add("null"); continue; } p.add(String.valueOf(n.val)); q.add(n.left); q.add(n.right); }
            while (!p.isEmpty() && p.get(p.size() - 1).equals("null")) p.remove(p.size() - 1);
            return "[" + String.join(",", p) + "]";
        }
        if (o instanceof Node n) {
            if (!n.neighbors.isEmpty()) return graphStr(n);
            List<Node> ns = new ArrayList<>(); for (Node x = n; x != null; x = x.next) ns.add(x);
            List<String> p = new ArrayList<>();
            for (Node x : ns) p.add("[" + x.val + "," + (x.random == null ? "null" : String.valueOf(ns.indexOf(x.random))) + "]");
            return "[" + String.join(",", p) + "]";
        }
        return String.valueOf(o);
    }

    /** Canonical form ignoring order of the top-level elements only (e.g. a list of points). */
    static String so(Object o) {
        List<String> p = new ArrayList<>();
        if (o instanceof Object[] x) for (Object v : x) p.add(s(v));
        else if (o instanceof Collection<?> c) for (Object v : c) p.add(s(v));
        else return s(o);
        Collections.sort(p);
        return "[" + String.join(",", p) + "]";
    }

    /** Canonical form ignoring order at every list level. */
    static String ss(Object o) {
        if (o instanceof int[] x) { int[] c = x.clone(); Arrays.sort(c); return s(c); }
        if (o instanceof Object[] x) return ss(Arrays.asList(x));
        if (o instanceof Collection<?> c) { List<String> p = new ArrayList<>(); for (Object v : c) p.add(ss(v)); Collections.sort(p); return "[" + String.join(",", p) + "]"; }
        if (o instanceof String str && str.startsWith("[")) return str;
        return s(o);
    }
}
