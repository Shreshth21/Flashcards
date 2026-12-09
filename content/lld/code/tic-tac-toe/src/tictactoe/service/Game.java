package tictactoe.service;

import java.util.ArrayDeque;
import java.util.Deque;
import tictactoe.model.Board;
import tictactoe.model.GameStatus;
import tictactoe.model.Mark;
import tictactoe.model.Move;
import tictactoe.player.Player;

/** Owns turn order and status. Never prints, so a console, UI or test can drive it. */
public class Game {
    private final Board board;
    private final WinChecker checker;
    private final Player[] players;
    private final Deque<Move> history = new ArrayDeque<>();
    private int turn;
    private GameStatus status = GameStatus.IN_PROGRESS;

    public Game(int n, Player first, Player second) {
        board = new Board(n);
        checker = new WinChecker(n);
        players = new Player[] {first, second};
    }

    /** Plays one turn for whoever is next. */
    public GameStatus playTurn() {
        if (status != GameStatus.IN_PROGRESS) throw new IllegalStateException("Game over: " + status);
        Move m = players[turn].nextMove(board);
        board.place(m);
        history.push(m);
        if (checker.record(m)) status = m.mark() == Mark.X ? GameStatus.X_WON : GameStatus.O_WON;
        else if (history.size() == board.size() * board.size()) status = GameStatus.DRAW;
        turn = 1 - turn;
        return status;
    }

    /** Undo the last move: clear the cell, reverse its counters, give the turn back. */
    public void undo() {
        Move m = history.pop();
        board.clear(m);
        checker.unrecord(m);
        status = GameStatus.IN_PROGRESS;
        turn = 1 - turn;
    }

    public GameStatus status() {
        return status;
    }

    public Board board() {
        return board;
    }

    public Player current() {
        return players[turn];
    }
}
