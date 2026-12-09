package atm.state;

import java.util.Map;
import java.util.TreeMap;
import atm.ATM;
import atm.bank.Card;

/** Check the cash box can make the amount, debit, then dispense; if the hardware fails, reverse. */
public class AuthenticatedState implements ATMState {
    private final ATM atm;

    public AuthenticatedState(ATM atm) {
        this.atm = atm;
    }

    public void insertCard(Card card) {
        atm.show("A card is already inserted");
    }

    public void enterPin(String pin) {
        atm.show("Already signed in");
    }

    public void withdraw(int rupees) {
        Map<Integer, Integer> notes = new TreeMap<>(java.util.Comparator.reverseOrder());
        if (rupees <= 0 || atm.cash().plan(rupees, notes) != 0) {
            atm.show("Can't dispense ₹" + rupees + " with the notes available");
            return;
        }
        String txn = atm.bank().debit(atm.card().account(), rupees * 100L);
        if (txn == null) {
            atm.show("Insufficient funds");
            return;
        }
        atm.setState(atm.dispensing());
        if (atm.hardwareDispense(notes)) {
            atm.cash().take(notes);
            atm.show("Take ₹" + rupees + ": " + notes);
        } else {
            atm.bank().reverse(txn);
            atm.show("Dispense failed: debit reversed");
        }
        atm.ejectCard();
    }

    public void eject() {
        atm.ejectCard();
    }

    public String name() {
        return "Authenticated";
    }
}
