package chess.game;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import chess.model.Board;
import chess.model.Color;
import chess.model.Move;
import chess.model.Position;

/** Turns, legality, history for undo, and the end of the game. */
public class Game {
    private final Board board;
    private final Deque<Move> history = new ArrayDeque<>();
    private Color turn = Color.WHITE;

    public Game(Board board) {
        this.board = board;
    }

    public Move play(String from, String to) {
        Position f = Position.of(from), t = Position.of(to);
        if (board.isEmpty(f) || board.at(f).color() != turn) throw new IllegalArgumentException("No " + turn + " piece on " + from);
        Move legal = board.legalMoves(turn).stream().filter(m -> m.from().equals(f) && m.to().equals(t)).findFirst()
                .orElseThrow(() -> new IllegalArgumentException(from + "-" + to + " is not legal"));
        board.apply(legal);
        history.push(legal);
        turn = turn.other();
        return legal;
    }

    public void undo() {
        board.undo(history.pop());
        turn = turn.other();
    }

    /** No legal move: checkmate if in check, otherwise stalemate. */
    public GameStatus status() {
        boolean inCheck = board.attacked(board.kingOf(turn), turn.other());
        List<Move> moves = board.legalMoves(turn);
        if (moves.isEmpty()) return inCheck ? GameStatus.CHECKMATE : GameStatus.STALEMATE;
        return inCheck ? GameStatus.CHECK : GameStatus.ACTIVE;
    }

    public Color turn() {
        return turn;
    }

    public Board board() {
        return board;
    }
}
