package snakeladder.dice;

import java.util.Random;

public class RandomDice implements Dice {
    private final Random random;
    private final int faces;

    public RandomDice(int faces, long seed) {
        this.faces = faces;
        this.random = new Random(seed);
    }

    public int roll() {
        return 1 + random.nextInt(faces);
    }
}
