package snakeladder.dice;

/** Passed into Game (dependency inversion), so tests can use a fixed sequence. */
public interface Dice {
    int roll();
}
