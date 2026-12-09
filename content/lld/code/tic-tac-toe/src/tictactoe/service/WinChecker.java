package tictactoe.service;

import tictactoe.model.Move;

/** O(1) per move: a counter per row, column and both diagonals; ±n means a full line. */
public class WinChecker {
    private final int n;
    private final int[] rows;
    private final int[] cols;
    private int diag;
    private int anti;

    public WinChecker(int n) {
        this.n = n;
        rows = new int[n];
        cols = new int[n];
    }

    /** Adds the move's weight and says whether it completed a line. */
    public boolean record(Move m) {
        return apply(m, m.mark().weight());
    }

    /** Reverses a move (undo). */
    public void unrecord(Move m) {
        apply(m, -m.mark().weight());
    }

    private boolean apply(Move m, int w) {
        rows[m.row()] += w;
        cols[m.col()] += w;
        if (m.row() == m.col()) diag += w;
        if (m.row() + m.col() == n - 1) anti += w;
        return Math.abs(rows[m.row()]) == n || Math.abs(cols[m.col()]) == n || Math.abs(diag) == n || Math.abs(anti) == n;
    }
}
