package atm.state;

import atm.ATM;
import atm.bank.Card;

public class DispensingState implements ATMState {
    private final ATM atm;

    public DispensingState(ATM atm) {
        this.atm = atm;
    }

    public void insertCard(Card card) {
        atm.show("Busy");
    }

    public void enterPin(String pin) {
        atm.show("Busy");
    }

    public void withdraw(int rupees) {
        atm.show("Busy");
    }

    public void eject() {
        atm.show("Busy");
    }

    public String name() {
        return "Dispensing";
    }
}
