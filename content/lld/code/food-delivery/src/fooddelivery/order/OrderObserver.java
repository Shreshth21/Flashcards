package fooddelivery.order;

/** The user's app, the restaurant's tablet and the partner's app all follow the order (Observer). */
public interface OrderObserver {
    void changed(Order order);
}
