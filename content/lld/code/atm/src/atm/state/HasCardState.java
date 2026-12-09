package atm.state;

import atm.ATM;
import atm.bank.Card;

/** Counts wrong PINs; the third keeps the card. */
public class HasCardState implements ATMState {
    private static final int MAX_TRIES = 3;
    private final ATM atm;
    private int tries;

    public HasCardState(ATM atm) {
        this.atm = atm;
    }

    public void insertCard(Card card) {
        atm.show("A card is already inserted");
    }

    public void enterPin(String pin) {
        if (atm.bank().verifyPin(atm.card(), pin)) {
            tries = 0;
            atm.setState(atm.authenticated());
            return;
        }
        if (++tries >= MAX_TRIES) {
            tries = 0;
            atm.show("Wrong PIN 3 times: card retained");
            atm.setCard(null);
            atm.setState(atm.idle());
        } else {
            atm.show("Wrong PIN, " + (MAX_TRIES - tries) + " tries left");
        }
    }

    public void withdraw(int rupees) {
        atm.show("Enter your PIN first");
    }

    public void eject() {
        atm.ejectCard();
    }

    public String name() {
        return "HasCard";
    }
}
