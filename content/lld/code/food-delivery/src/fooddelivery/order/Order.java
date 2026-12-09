package fooddelivery.order;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import fooddelivery.model.Restaurant;
import fooddelivery.partner.DeliveryPartner;
import fooddelivery.pricing.Price;

public class Order {
    private final String id;
    private final String user;
    private final Restaurant restaurant;
    private final Price price;
    private final List<OrderObserver> observers = new CopyOnWriteArrayList<>();
    private OrderState state = OrderState.PLACED;
    private DeliveryPartner partner;

    public Order(String id, String user, Restaurant restaurant, Price price) {
        this.id = id;
        this.user = user;
        this.restaurant = restaurant;
        this.price = price;
    }

    public void subscribe(OrderObserver o) {
        observers.add(o);
    }

    public synchronized void advance(OrderState next) {
        if (!state.canMoveTo(next)) throw new IllegalStateException(state + " → " + next + " is not allowed");
        state = next;
        for (OrderObserver o : observers) o.changed(this);
    }

    public String id() {
        return id;
    }

    public String user() {
        return user;
    }

    public Restaurant restaurant() {
        return restaurant;
    }

    public Price price() {
        return price;
    }

    public OrderState state() {
        return state;
    }

    public DeliveryPartner partner() {
        return partner;
    }

    void setPartner(DeliveryPartner p) {
        partner = p;
    }
}
