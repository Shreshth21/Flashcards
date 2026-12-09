package vendingmachine.model;

import java.util.HashMap;
import java.util.Map;

/** Products and counts per slot. Its own class: states only coordinate (SRP). */
public class Inventory {
    private final Map<String, Product> products = new HashMap<>();
    private final Map<String, Integer> counts = new HashMap<>();

    public void stock(String slot, Product product, int count) {
        products.put(slot, product);
        counts.merge(slot, count, Integer::sum);
    }

    public Product product(String slot) {
        Product p = products.get(slot);
        if (p == null) throw new IllegalArgumentException("No such slot " + slot);
        return p;
    }

    public boolean inStock(String slot) {
        return counts.getOrDefault(slot, 0) > 0;
    }

    public void take(String slot) {
        if (!inStock(slot)) throw new IllegalStateException(slot + " is sold out");
        counts.merge(slot, -1, Integer::sum);
    }
}
