package snakeladder;

import java.util.List;
import java.util.Map;
import snakeladder.dice.FixedDice;
import snakeladder.dice.RandomDice;
import snakeladder.model.Board;
import snakeladder.model.Player;
import snakeladder.service.Game;

/** Demo: a short scripted game on a 20-square board, then a full random game. */
public class Main {
    public static void main(String[] args) {
        Board small = new Board(20, Map.of(3, 11, 17, 4, 12, 19));
        Game scripted = new Game(small, new FixedDice(List.of(3, 5, 1, 6, 6, 6, 1)),
                List.of(new Player("Ana"), new Player("Ben")));
        List<Player> order = scripted.play();
        scripted.log().forEach(System.out::println);
        System.out.println("Ranking: " + order.stream().map(Player::name).toList());

        Game full = new Game(Board.standard(), new RandomDice(6, 42), List.of(new Player("Ana"), new Player("Ben"), new Player("Che")));
        List<Player> ranking = full.play();
        System.out.println("Full game took " + full.log().size() + " turns. Ranking: " + ranking.stream().map(Player::name).toList());
    }
}
