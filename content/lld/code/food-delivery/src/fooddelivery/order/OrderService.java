package fooddelivery.order;

import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import fooddelivery.model.Cart;
import fooddelivery.partner.AssignmentStrategy;
import fooddelivery.partner.DeliveryPartner;
import fooddelivery.pricing.Coupon;
import fooddelivery.pricing.DeliveryFee;
import fooddelivery.pricing.ItemsTotal;
import fooddelivery.pricing.Price;
import fooddelivery.pricing.Tax;

public class OrderService {
    private final List<DeliveryPartner> partners;
    private final AssignmentStrategy assignment;
    private final AtomicInteger ids = new AtomicInteger();

    public OrderService(List<DeliveryPartner> partners, AssignmentStrategy assignment) {
        this.partners = partners;
        this.assignment = assignment;
    }

    /** The bill is built in rule order: coupon on items, then delivery, then tax on the result. */
    public Order place(String user, Cart cart, String couponCode, List<OrderObserver> observers) {
        if (cart.items().isEmpty()) throw new IllegalStateException("Cart is empty");
        Price p = new ItemsTotal(cart.subtotal());
        if (couponCode != null) p = new Coupon(p, couponCode, 20, 10_000);
        p = new DeliveryFee(p, 4_000, 50_000);
        p = new Tax(p, 5);
        Order o = new Order("O" + ids.incrementAndGet(), user, cart.restaurant(), p);
        observers.forEach(o::subscribe);
        cart.clear();
        return o;
    }

    /** Called when the food is nearly ready, not at order time, so partners don't wait at the kitchen. */
    public boolean assignPartner(Order o) {
        for (DeliveryPartner p : assignment.rank(o, partners)) {
            if (p.tryAssign()) {
                o.setPartner(p);
                return true;
            }
        }
        return false;
    }

    public void delivered(Order o) {
        o.advance(OrderState.DELIVERED);
        o.partner().release();
    }
}
