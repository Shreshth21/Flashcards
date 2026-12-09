package chess.piece;

import java.util.ArrayList;
import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;

public class Queen extends Piece {
    public Queen(Color c) {
        super(c);
    }

    public List<Position> candidateMoves(Board b, Position from) {
        List<Position> out = new ArrayList<>(slide(b, from, Rook.DIRS));
        out.addAll(slide(b, from, Bishop.DIRS));
        return out;
    }

    public char letter() {
        return 'Q';
    }
}
