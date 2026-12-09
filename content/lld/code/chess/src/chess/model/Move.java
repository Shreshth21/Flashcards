package chess.model;

import chess.piece.Piece;

/** A Command: stores what it captured and whether it promoted, so undo is exact. */
public final class Move {
    private final Position from;
    private final Position to;
    private Piece moved;
    private Piece captured;
    private Piece promotedTo;
    private boolean firstMove;

    public Move(Position from, Position to) {
        this.from = from;
        this.to = to;
    }

    public Position from() {
        return from;
    }

    public Position to() {
        return to;
    }

    public Piece captured() {
        return captured;
    }

    void apply(Board b) {
        moved = b.at(from);
        captured = b.at(to);
        firstMove = !moved.hasMoved();
        b.put(to, moved);
        b.put(from, null);
        moved.setMoved(true);
        if (moved.promotesAt(to)) {
            promotedTo = moved.promote();
            b.put(to, promotedTo);
        }
    }

    void undo(Board b) {
        b.put(from, moved);
        b.put(to, captured);
        if (firstMove) moved.setMoved(false);
    }

    @Override
    public String toString() {
        return from + "-" + to + (promotedTo != null ? "=" + promotedTo.symbol() : "");
    }
}
