package chess.piece;

import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

public class Bishop extends Piece {
    static final int[][] DIRS = {{1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

    public Bishop(Color c) {
        super(c);
    }

    public List<Position> candidateMoves(Board b, Position from) {
        return slide(b, from, DIRS);
    }

    public char letter() {
        return 'B';
    }
}
