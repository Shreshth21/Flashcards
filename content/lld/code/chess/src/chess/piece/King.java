package chess.piece;

import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

/** One square any way. (Castling would be one more candidate, flagged on the Move.) */
public class King extends Piece {
    private static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

    public King(Color c) {
        super(c);
    }

    public List<Position> candidateMoves(Board b, Position from) {
        return jumps(b, from, STEPS);
    }

    public char letter() {
        return 'K';
    }
}
