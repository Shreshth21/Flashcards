package fooddelivery.pricing;

import java.util.List;

public class ItemsTotal implements Price {
    private final long subtotal;

    public ItemsTotal(long subtotal) {
        this.subtotal = subtotal;
    }

    public long total() {
        return subtotal;
    }

    public List<String> lines() {
        return List.of("Items ₹" + subtotal / 100);
    }
}
