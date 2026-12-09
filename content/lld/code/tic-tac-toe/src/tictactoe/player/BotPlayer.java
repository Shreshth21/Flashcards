package tictactoe.player;

import tictactoe.model.Board;
import tictactoe.model.Mark;
import tictactoe.model.Move;

/** A simple bot: the centre if free, else the first free cell. Swap in minimax without touching Game. */
public class BotPlayer implements Player {
    private final Mark mark;

    public BotPlayer(Mark mark) {
        this.mark = mark;
    }

    public String name() {
        return "Bot";
    }

    public Mark mark() {
        return mark;
    }

    public Move nextMove(Board board) {
        int mid = board.size() / 2;
        if (board.isFree(mid, mid)) return new Move(mid, mid, mark);
        for (int r = 0; r < board.size(); r++)
            for (int c = 0; c < board.size(); c++)
                if (board.isFree(r, c)) return new Move(r, c, mark);
        throw new IllegalStateException("Board is full");
    }
}
