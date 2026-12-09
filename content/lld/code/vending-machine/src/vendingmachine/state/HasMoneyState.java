package vendingmachine.state;

import java.util.List;
import java.util.Optional;
import vendingmachine.VendingMachine;
import vendingmachine.model.Coin;
import vendingmachine.model.Product;

public class HasMoneyState implements State {
    private final VendingMachine m;

    public HasMoneyState(VendingMachine m) {
        this.m = m;
    }

    public void insert(Coin coin) {
        m.addToBalance(coin);
    }

    public void select(String slot) {
        Product p = m.inventory().product(slot);
        if (!m.inventory().inStock(slot)) {
            m.show(p.name() + " is sold out");
            return;
        }
        if (m.balance() < p.pricePaise()) {
            m.show("Insert ₹" + (p.pricePaise() - m.balance()) / 100 + " more for " + p.name());
            return;
        }
        // Check change can be made before taking the money: otherwise refuse the sale.
        Optional<List<Coin>> change = m.changeFor(m.balance() - p.pricePaise());
        if (change.isEmpty()) {
            m.show("Can't make change, refunding");
            m.refund();
            m.setState(m.idle());
            return;
        }
        m.setState(m.dispensing());
        m.dispense(slot, p, change.get());
        m.setState(m.idle());
    }

    public void cancel() {
        m.refund();
        m.setState(m.idle());
    }

    public String name() {
        return "HasMoney";
    }
}
