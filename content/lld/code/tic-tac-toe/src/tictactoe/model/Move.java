package tictactoe.model;

/** One move; kept on a stack so it can be undone (Command). */
public record Move(int row, int col, Mark mark) {
}
