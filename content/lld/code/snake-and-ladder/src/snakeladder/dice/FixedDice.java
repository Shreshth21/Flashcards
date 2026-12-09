package snakeladder.dice;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

/** Returns a scripted sequence: every move in a test is predictable. */
public class FixedDice implements Dice {
    private final Deque<Integer> rolls;

    public FixedDice(List<Integer> rolls) {
        this.rolls = new ArrayDeque<>(rolls);
    }

    public int roll() {
        Integer r = rolls.poll();
        if (r == null) throw new IllegalStateException("No more scripted rolls");
        return r;
    }
}
