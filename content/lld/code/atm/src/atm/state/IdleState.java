package atm.state;

import atm.ATM;
import atm.bank.Card;

public class IdleState implements ATMState {
    private final ATM atm;

    public IdleState(ATM atm) {
        this.atm = atm;
    }

    public void insertCard(Card card) {
        atm.setCard(card);
        atm.setState(atm.hasCard());
    }

    public void enterPin(String pin) {
        atm.show("Insert a card first");
    }

    public void withdraw(int rupees) {
        atm.show("Insert a card first");
    }

    public void eject() {
        atm.show("No card");
    }

    public String name() {
        return "Idle";
    }
}
