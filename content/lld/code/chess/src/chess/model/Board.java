package chess.model;

import java.util.ArrayList;
import java.util.List;
import chess.piece.Bishop;
import chess.piece.King;
import chess.piece.Knight;
import chess.piece.Pawn;
import chess.piece.Piece;
import chess.piece.Queen;
import chess.piece.Rook;

/** 8×8 squares. Asks pieces for their moves; never needs to know which piece it is (open/closed). */
public class Board {
    private final Piece[][] squares = new Piece[8][8];

    public Piece at(Position p) {
        return squares[p.file()][p.rank()];
    }

    public void put(Position p, Piece piece) {
        squares[p.file()][p.rank()] = piece;
    }

    public boolean isEmpty(Position p) {
        return at(p) == null;
    }

    public void apply(Move m) {
        m.apply(this);
    }

    public void undo(Move m) {
        m.undo(this);
    }

    public boolean attacked(Position target, Color by) {
        for (int f = 0; f < 8; f++)
            for (int r = 0; r < 8; r++) {
                Piece p = squares[f][r];
                if (p != null && p.color() == by && p.attacks(this, new Position(f, r), target)) return true;
            }
        return false;
    }

    public Position kingOf(Color c) {
        for (int f = 0; f < 8; f++)
            for (int r = 0; r < 8; r++)
                if (squares[f][r] instanceof King k && k.color() == c) return new Position(f, r);
        throw new IllegalStateException("No king");
    }

    /** Candidate moves that don't leave the mover's own king attacked: apply, test, undo. */
    public List<Move> legalMoves(Color side) {
        List<Move> out = new ArrayList<>();
        for (int f = 0; f < 8; f++)
            for (int r = 0; r < 8; r++) {
                Piece p = squares[f][r];
                if (p == null || p.color() != side) continue;
                Position from = new Position(f, r);
                for (Position to : p.candidateMoves(this, from)) {
                    Move m = new Move(from, to);
                    apply(m);
                    boolean safe = !attacked(kingOf(side), side.other());
                    undo(m);
                    if (safe) out.add(m);
                }
            }
        return out;
    }

    public static Board standard() {
        Board b = new Board();
        Color[] colors = {Color.WHITE, Color.BLACK};
        for (Color c : colors) {
            int back = c == Color.WHITE ? 0 : 7, pawns = c == Color.WHITE ? 1 : 6;
            Piece[] row = {new Rook(c), new Knight(c), new Bishop(c), new Queen(c), new King(c), new Bishop(c), new Knight(c), new Rook(c)};
            for (int f = 0; f < 8; f++) {
                b.put(new Position(f, back), row[f]);
                b.put(new Position(f, pawns), new Pawn(c));
            }
        }
        return b;
    }

    public String render() {
        StringBuilder sb = new StringBuilder();
        for (int r = 7; r >= 0; r--) {
            for (int f = 0; f < 8; f++) sb.append(squares[f][r] == null ? '.' : squares[f][r].symbol());
            sb.append('\n');
        }
        return sb.toString();
    }
}
