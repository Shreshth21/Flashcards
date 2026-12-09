package tictactoe.player;

import tictactoe.model.Board;
import tictactoe.model.Mark;
import tictactoe.model.Move;

/** A human and a bot are interchangeable (Strategy): Game only asks for the next move. */
public interface Player {
    String name();

    Mark mark();

    Move nextMove(Board board);
}
