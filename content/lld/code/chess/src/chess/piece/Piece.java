package chess.piece;

import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

/** Each piece lists its own moves. Every subclass must answer, even with an empty list (Liskov). */
public abstract class Piece {
    private final Color color;
    private boolean moved;

    protected Piece(Color color) {
        this.color = color;
    }

    public Color color() {
        return color;
    }

    public boolean hasMoved() {
        return moved;
    }

    public void setMoved(boolean moved) {
        this.moved = moved;
    }

    public abstract List<Position> candidateMoves(Board b, Position from);

    public abstract char letter();

    /** Squares this piece attacks; for every piece but the pawn, the same as where it can move. */
    public boolean attacks(Board b, Position from, Position target) {
        return candidateMoves(b, from).contains(target);
    }

    public boolean promotesAt(Position to) {
        return false;
    }

    public Piece promote() {
        throw new UnsupportedOperationException();
    }

    public char symbol() {
        return color == Color.WHITE ? letter() : Character.toLowerCase(letter());
    }

    /** Shared helper for rook, bishop and queen: slide until blocked. */
    protected List<Position> slide(Board b, Position from, int[][] dirs) {
        List<Position> out = new java.util.ArrayList<>();
        for (int[] d : dirs) {
            Position p = from.plus(d[0], d[1]);
            while (p.onBoard()) {
                if (b.isEmpty(p)) out.add(p);
                else {
                    if (b.at(p).color() != color) out.add(p);
                    break;
                }
                p = p.plus(d[0], d[1]);
            }
        }
        return out;
    }

    /** Shared helper for king and knight: fixed jumps. */
    protected List<Position> jumps(Board b, Position from, int[][] offsets) {
        List<Position> out = new java.util.ArrayList<>();
        for (int[] o : offsets) {
            Position p = from.plus(o[0], o[1]);
            if (p.onBoard() && (b.isEmpty(p) || b.at(p).color() != color)) out.add(p);
        }
        return out;
    }
}
