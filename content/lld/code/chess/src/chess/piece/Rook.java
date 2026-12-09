package chess.piece;

import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

public class Rook extends Piece {
    static final int[][] DIRS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    public Rook(Color c) {
        super(c);
    }

    public List<Position> candidateMoves(Board b, Position from) {
        return slide(b, from, DIRS);
    }

    public char letter() {
        return 'R';
    }
}
