package atm;

import java.util.concurrent.atomic.AtomicBoolean;
import atm.bank.Card;
import atm.bank.InMemoryBank;
import atm.cash.NoteHandler;

/** Demo: wrong PIN, a withdrawal broken into notes, an impossible amount, and a jam that reverses the debit. */
public class Main {
    public static void main(String[] args) {
        InMemoryBank bank = new InMemoryBank();
        Card card = new Card("4111-0001", "ACC-1");
        bank.open(card, "4321", 1_000_000);
        NoteHandler cash = new NoteHandler(2000, 5);
        cash.then(new NoteHandler(500, 10)).then(new NoteHandler(200, 10)).then(new NoteHandler(100, 10));
        AtomicBoolean jam = new AtomicBoolean(false);
        ATM atm = new ATM(bank, cash, notes -> !jam.get());

        System.out.println("PIN before card:");
        atm.enterPin("4321");
        System.out.println("Card, wrong PIN, right PIN, withdraw ₹3,700:");
        atm.insertCard(card);
        atm.enterPin("0000");
        atm.enterPin("4321");
        atm.withdraw(3_700);
        System.out.println("Balance now ₹" + bank.balance("ACC-1") / 100);

        System.out.println("Withdraw ₹150 (no ₹50 notes):");
        atm.insertCard(card);
        atm.enterPin("4321");
        atm.withdraw(150);

        System.out.println("Withdraw ₹1,000 but the dispenser jams:");
        jam.set(true);
        atm.withdraw(1_000);
        System.out.println("Balance still ₹" + bank.balance("ACC-1") / 100);
    }
}
