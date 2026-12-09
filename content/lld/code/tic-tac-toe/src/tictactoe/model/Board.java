package tictactoe.model;

/** Holds the cells and validates a move. Knows nothing about turns or winning. */
public class Board {
    private final Mark[][] cells;

    public Board(int n) {
        cells = new Mark[n][n];
    }

    public int size() {
        return cells.length;
    }

    public boolean isFree(int row, int col) {
        return row >= 0 && col >= 0 && row < size() && col < size() && cells[row][col] == null;
    }

    public void place(Move m) {
        if (!isFree(m.row(), m.col())) throw new IllegalArgumentException("Cell taken or off the board: " + m.row() + "," + m.col());
        cells[m.row()][m.col()] = m.mark();
    }

    public void clear(Move m) {
        cells[m.row()][m.col()] = null;
    }

    public Mark at(int row, int col) {
        return cells[row][col];
    }

    public String render() {
        StringBuilder sb = new StringBuilder();
        for (Mark[] row : cells) {
            for (Mark c : row) sb.append(c == null ? '.' : c.name().charAt(0));
            sb.append('\n');
        }
        return sb.toString();
    }
}
