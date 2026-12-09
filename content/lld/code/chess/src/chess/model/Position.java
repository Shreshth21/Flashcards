package chess.model;

/** file 0–7 = a–h, rank 0–7 = 1–8. */
public record Position(int file, int rank) {
    public boolean onBoard() {
        return file >= 0 && file < 8 && rank >= 0 && rank < 8;
    }

    public Position plus(int df, int dr) {
        return new Position(file + df, rank + dr);
    }

    public static Position of(String sq) {
        return new Position(sq.charAt(0) - 'a', sq.charAt(1) - '1');
    }

    @Override
    public String toString() {
        return "" + (char) ('a' + file) + (rank + 1);
    }
}
