package fooddelivery.model;

import java.util.LinkedHashMap;
import java.util.Map;

/** One restaurant per cart: one kitchen, one pickup, one partner. */
public class Cart {
    private Restaurant restaurant;
    private final Map<MenuItem, Integer> items = new LinkedHashMap<>();

    public void add(Restaurant r, String itemId, int qty) {
        if (restaurant != null && !restaurant.id().equals(r.id()))
            throw new IllegalStateException("Cart has items from " + restaurant.name() + ". Clear it to order from " + r.name());
        MenuItem item = r.menu().get(itemId);
        if (item == null) throw new IllegalArgumentException("No " + itemId + " at " + r.name());
        restaurant = r;
        items.merge(item, qty, Integer::sum);
    }

    public void clear() {
        restaurant = null;
        items.clear();
    }

    public Restaurant restaurant() {
        return restaurant;
    }

    public Map<MenuItem, Integer> items() {
        return items;
    }

    public long subtotal() {
        return items.entrySet().stream().mapToLong(e -> e.getKey().pricePaise() * e.getValue()).sum();
    }
}
