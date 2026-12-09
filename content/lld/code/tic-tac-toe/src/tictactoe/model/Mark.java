package tictactoe.model;

/** X counts +1 and O counts −1 on the win counters. */
public enum Mark {
    X(1), O(-1);

    private final int weight;

    Mark(int weight) {
        this.weight = weight;
    }

    public int weight() {
        return weight;
    }
}
