package vendingmachine;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import vendingmachine.model.Coin;
import vendingmachine.model.CoinBox;
import vendingmachine.model.Inventory;
import vendingmachine.model.Product;
import vendingmachine.state.DispensingState;
import vendingmachine.state.HasMoneyState;
import vendingmachine.state.IdleState;
import vendingmachine.state.State;

/** The context: forwards every button to the current state. */
public final class VendingMachine {
    private final Inventory inventory;
    private final CoinBox coinBox;
    private final State idle = new IdleState(this);
    private final State hasMoney = new HasMoneyState(this);
    private final State dispensing = new DispensingState(this);
    private final List<Coin> inserted = new ArrayList<>();
    private State state = idle;

    public VendingMachine(Inventory inventory, CoinBox coinBox) {
        this.inventory = inventory;
        this.coinBox = coinBox;
    }

    // Buttons
    public void insert(Coin coin) {
        state.insert(coin);
    }

    public void select(String slot) {
        state.select(slot);
    }

    public void cancel() {
        state.cancel();
    }

    // Used by the states
    public void setState(State s) {
        state = s;
    }

    public State idle() {
        return idle;
    }

    public State hasMoney() {
        return hasMoney;
    }

    public State dispensing() {
        return dispensing;
    }

    public Inventory inventory() {
        return inventory;
    }

    public void addToBalance(Coin coin) {
        inserted.add(coin);
    }

    public long balance() {
        return inserted.stream().mapToLong(Coin::paise).sum();
    }

    /** Change from the machine's coins plus the ones just inserted. */
    public Optional<List<Coin>> changeFor(long amount) {
        coinBox.addAll(inserted);
        Optional<List<Coin>> plan = coinBox.plan(amount);
        coinBox.take(inserted);
        return plan;
    }

    public void dispense(String slot, Product p, List<Coin> change) {
        coinBox.addAll(inserted);
        coinBox.take(change);
        inventory.take(slot);
        inserted.clear();
        show("Dispensed " + p.name() + (change.isEmpty() ? "" : ", change " + change));
    }

    public void refund() {
        if (!inserted.isEmpty()) show("Refunded " + inserted);
        inserted.clear();
    }

    public void show(String message) {
        System.out.println("  [" + state.name() + "] " + message);
    }

    public String stateName() {
        return state.name();
    }
}
