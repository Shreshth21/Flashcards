package tictactoe;

import java.util.List;
import tictactoe.model.GameStatus;
import tictactoe.model.Mark;
import tictactoe.player.BotPlayer;
import tictactoe.player.ScriptedPlayer;
import tictactoe.service.Game;

/** Demo: a scripted game X wins on the diagonal, an undo, and a bot game. */
public class Main {
    public static void main(String[] args) {
        Game g = new Game(3,
                new ScriptedPlayer("Ana", Mark.X, List.of(new int[] {0, 0}, new int[] {1, 1}, new int[] {2, 2})),
                new ScriptedPlayer("Ben", Mark.O, List.of(new int[] {0, 1}, new int[] {0, 2})));
        while (g.playTurn() == GameStatus.IN_PROGRESS) {
            // keep playing
        }
        System.out.print(g.board().render());
        System.out.println("Result: " + g.status());

        g.undo();
        System.out.println("After undo: " + g.status() + ", " + g.current().name() + " to play");

        Game bot = new Game(3, new BotPlayer(Mark.X), new BotPlayer(Mark.O));
        while (bot.playTurn() == GameStatus.IN_PROGRESS) {
            // bots play until someone wins or the board fills
        }
        System.out.print(bot.board().render());
        System.out.println("Bot game: " + bot.status());
    }
}
