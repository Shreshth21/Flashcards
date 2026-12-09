package fooddelivery;

import java.util.List;
import java.util.Map;
import fooddelivery.model.Cart;
import fooddelivery.model.Location;
import fooddelivery.model.MenuItem;
import fooddelivery.model.Restaurant;
import fooddelivery.order.Order;
import fooddelivery.order.OrderObserver;
import fooddelivery.order.OrderService;
import fooddelivery.order.OrderState;
import fooddelivery.partner.DeliveryPartner;
import fooddelivery.partner.NearestPartner;

/** Demo: one-restaurant cart, a stacked bill, the order's journey, and a refused jump in state. */
public class Main {
    public static void main(String[] args) {
        Restaurant meghana = new Restaurant("r1", "Meghana Foods", new Location(0, 0),
                Map.of("biryani", new MenuItem("biryani", "Chicken biryani", 32_000), "kebab", new MenuItem("kebab", "Chicken kebab", 24_000)));
        Restaurant truffles = new Restaurant("r2", "Truffles", new Location(5, 5), Map.of("burger", new MenuItem("burger", "Burger", 25_000)));
        Cart cart = new Cart();
        cart.add(meghana, "biryani", 1);
        cart.add(meghana, "kebab", 1);
        try {
            cart.add(truffles, "burger", 1);
        } catch (IllegalStateException e) {
            System.out.println("Refused: " + e.getMessage());
        }

        OrderService svc = new OrderService(List.of(new DeliveryPartner("Ravi", new Location(3, 4)), new DeliveryPartner("Sana", new Location(1, 1))), new NearestPartner());
        OrderObserver app = o -> System.out.println("  Ana's app: " + o.id() + " " + o.state() + (o.partner() != null && o.state() == OrderState.PICKED_UP ? " by " + o.partner().name() : ""));
        Order order = svc.place("ana", cart, "FEAST20", List.of(app));
        System.out.println("Bill: " + order.price().lines() + " = ₹" + order.price().total() / 100);

        order.advance(OrderState.ACCEPTED);
        order.advance(OrderState.PREPARING);
        svc.assignPartner(order);
        order.advance(OrderState.READY);
        order.advance(OrderState.PICKED_UP);
        svc.delivered(order);
        try {
            order.advance(OrderState.CANCELLED);
        } catch (IllegalStateException e) {
            System.out.println("Refused: " + e.getMessage());
        }
    }
}
