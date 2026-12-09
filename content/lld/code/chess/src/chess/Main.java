package chess;

import chess.game.Game;
import chess.model.Board;
import chess.model.Color;
import chess.model.Position;
import chess.piece.King;
import chess.piece.Pawn;
import chess.piece.Queen;

/** Demo: an illegal move refused, fool's mate, an undo, a stalemate and a promotion. */
public class Main {
    public static void main(String[] args) {
        Game g = new Game(Board.standard());
        try {
            g.play("e2", "e5");
        } catch (IllegalArgumentException e) {
            System.out.println("Refused: " + e.getMessage());
        }
        for (String[] m : new String[][] {{"f2", "f3"}, {"e7", "e5"}, {"g2", "g4"}, {"d8", "h4"}}) g.play(m[0], m[1]);
        System.out.print(g.board().render());
        System.out.println("After fool's mate: " + g.status());
        g.undo();
        System.out.println("Undo the queen move: " + g.turn() + " to play, " + g.status());

        Board s = new Board();
        s.put(Position.of("h8"), new King(Color.BLACK));
        s.put(Position.of("e6"), new Queen(Color.WHITE));
        s.put(Position.of("g6"), new King(Color.WHITE));
        Game end = new Game(s);
        end.play("e6", "e8");
        System.out.println("Qe8: " + end.status());
        end.undo();
        end.play("e6", "f7");
        System.out.println("Qf7 instead: black is not in check but has no legal move: " + end.status());

        Board p = new Board();
        p.put(Position.of("a1"), new King(Color.WHITE));
        p.put(Position.of("h1"), new King(Color.BLACK));
        p.put(Position.of("b7"), new Pawn(Color.WHITE));
        Game promo = new Game(p);
        System.out.println("Pawn reaches the last rank: " + promo.play("b7", "b8") + ", status " + promo.status());
    }
}
