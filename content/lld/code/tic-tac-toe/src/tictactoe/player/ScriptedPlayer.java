package tictactoe.player;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import tictactoe.model.Board;
import tictactoe.model.Mark;
import tictactoe.model.Move;

/** Stands in for a human reading input: plays a fixed list of cells (handy in tests too). */
public class ScriptedPlayer implements Player {
    private final String name;
    private final Mark mark;
    private final Deque<int[]> cells;

    public ScriptedPlayer(String name, Mark mark, List<int[]> cells) {
        this.name = name;
        this.mark = mark;
        this.cells = new ArrayDeque<>(cells);
    }

    public String name() {
        return name;
    }

    public Mark mark() {
        return mark;
    }

    public Move nextMove(Board board) {
        int[] c = cells.poll();
        if (c == null) throw new IllegalStateException(name + " has no moves left");
        return new Move(c[0], c[1], mark);
    }
}
