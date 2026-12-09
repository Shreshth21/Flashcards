package snakeladder.model;

public class Player {
    private final String name;
    private int position;

    public Player(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }

    public int position() {
        return position;
    }

    public void moveTo(int square) {
        position = square;
    }
}
