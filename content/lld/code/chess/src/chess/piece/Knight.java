package chess.piece;

import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

public class Knight extends Piece {
    private static final int[][] JUMPS = {{1, 2}, {2, 1}, {2, -1}, {1, -2}, {-1, -2}, {-2, -1}, {-2, 1}, {-1, 2}};

    public Knight(Color c) {
        super(c);
    }

    public List<Position> candidateMoves(Board b, Position from) {
        return jumps(b, from, JUMPS);
    }

    public char letter() {
        return 'N';
    }
}
