package vendingmachine.state;

import vendingmachine.VendingMachine;
import vendingmachine.model.Coin;

public class IdleState implements State {
    private final VendingMachine m;

    public IdleState(VendingMachine m) {
        this.m = m;
    }

    public void insert(Coin coin) {
        m.addToBalance(coin);
        m.setState(m.hasMoney());
    }

    public void select(String slot) {
        m.show("Insert money first");
    }

    public void cancel() {
        m.show("Nothing to cancel");
    }

    public String name() {
        return "Idle";
    }
}
