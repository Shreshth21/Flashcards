package snakeladder.service;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import snakeladder.dice.Dice;
import snakeladder.model.Board;
import snakeladder.model.Player;

/** Players take turns from a queue; finished players leave it, so the game can rank everyone. */
public class Game {
    private final Board board;
    private final Dice dice;
    private final Deque<Player> queue;
    private final List<Player> rankings = new ArrayList<>();
    private final List<String> log = new ArrayList<>();

    public Game(Board board, Dice dice, List<Player> players) {
        if (players.size() < 2) throw new IllegalArgumentException("Need at least two players");
        this.board = board;
        this.dice = dice;
        this.queue = new ArrayDeque<>(players);
    }

    /** Plays until only one player is left on the board. */
    public List<Player> play() {
        while (queue.size() > 1) turn();
        rankings.addAll(queue);
        return rankings;
    }

    private void turn() {
        Player p = queue.poll();
        int roll = dice.roll();
        int from = p.position();
        int landed = Math.min(from + roll, board.size());
        int to = board.next(from, roll);
        p.moveTo(to);
        String how = from + roll > board.size() ? " (overshoot, stays)" : board.isSnake(landed) ? " (snake at " + landed + ")" : board.isLadder(landed) ? " (ladder at " + landed + ")" : "";
        log.add(p.name() + " rolls " + roll + ": " + from + " -> " + to + how);
        if (to == board.size()) rankings.add(p);
        else queue.offer(p);
    }

    public List<String> log() {
        return log;
    }
}
