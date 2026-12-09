package chess.piece;

import java.util.ArrayList;
import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

/** The awkward one: moves forward, captures diagonally, two from the start, promotes. All of it lives here. */
public class Pawn extends Piece {
    public Pawn(Color c) {
        super(c);
    }

    private int dir() {
        return color() == Color.WHITE ? 1 : -1;
    }

    public List<Position> candidateMoves(Board b, Position from) {
        List<Position> out = new ArrayList<>();
        Position one = from.plus(0, dir());
        if (one.onBoard() && b.isEmpty(one)) {
            out.add(one);
            Position two = from.plus(0, 2 * dir());
            if (!hasMoved() && two.onBoard() && b.isEmpty(two)) out.add(two);
        }
        for (int df : new int[] {-1, 1}) {
            Position d = from.plus(df, dir());
            if (d.onBoard() && !b.isEmpty(d) && b.at(d).color() != color()) out.add(d);
        }
        return out;
    }

    @Override
    public boolean attacks(Board b, Position from, Position target) {
        return target.rank() == from.rank() + dir() && Math.abs(target.file() - from.file()) == 1;
    }

    @Override
    public boolean promotesAt(Position to) {
        return to.rank() == (color() == Color.WHITE ? 7 : 0);
    }

    @Override
    public Piece promote() {
        return new Queen(color());
    }

    public char letter() {
        return 'P';
    }
}
