package snakeladder.model;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Snakes and ladders are one map of jumps: both move you from one square to another. */
public class Board {
    private final int size;
    private final Map<Integer, Integer> jumps;

    public Board(int size, Map<Integer, Integer> jumps) {
        this.size = size;
        this.jumps = Map.copyOf(jumps);
        validate();
    }

    public int size() {
        return size;
    }

    /** Where a player lands: overshooting the last square means staying put. */
    public int next(int from, int roll) {
        int to = from + roll;
        if (to > size) return from;
        return jumps.getOrDefault(to, to);
    }

    public boolean isSnake(int square) {
        return jumps.containsKey(square) && jumps.get(square) < square;
    }

    public boolean isLadder(int square) {
        return jumps.containsKey(square) && jumps.get(square) > square;
    }

    // Built once, checked once: no jump off the board, none from the last square, no loops.
    private void validate() {
        for (Map.Entry<Integer, Integer> e : jumps.entrySet()) {
            int from = e.getKey(), to = e.getValue();
            if (from < 1 || from >= size || to < 1 || to > size || from == to)
                throw new IllegalArgumentException("Bad jump " + from + " -> " + to);
        }
        for (int start : jumps.keySet()) {
            Set<Integer> seen = new HashSet<>();
            int at = start;
            while (jumps.containsKey(at)) {
                if (!seen.add(at)) throw new IllegalArgumentException("Jumps loop from " + start);
                at = jumps.get(at);
            }
        }
    }

    public static Board standard() {
        Map<Integer, Integer> j = new HashMap<>();
        j.put(16, 6);
        j.put(47, 26);
        j.put(62, 19);
        j.put(98, 78);
        j.put(4, 14);
        j.put(9, 31);
        j.put(28, 84);
        j.put(71, 91);
        return new Board(100, j);
    }
}
