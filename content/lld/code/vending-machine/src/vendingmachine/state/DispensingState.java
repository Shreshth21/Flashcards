package vendingmachine.state;

import vendingmachine.VendingMachine;
import vendingmachine.model.Coin;

/** While the product drops, every button is ignored. */
public class DispensingState implements State {
    private final VendingMachine m;

    public DispensingState(VendingMachine m) {
        this.m = m;
    }

    public void insert(Coin coin) {
        m.show("Please wait, dispensing");
    }

    public void select(String slot) {
        m.show("Please wait, dispensing");
    }

    public void cancel() {
        m.show("Too late to cancel");
    }

    public String name() {
        return "Dispensing";
    }
}
