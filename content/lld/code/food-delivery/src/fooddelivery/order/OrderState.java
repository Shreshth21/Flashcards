package fooddelivery.order;

import java.util.List;
import java.util.Map;

public enum OrderState {
    PLACED, ACCEPTED, PREPARING, READY, PICKED_UP, DELIVERED, REJECTED, CANCELLED;

    private static final Map<OrderState, List<OrderState>> NEXT = Map.of(
            PLACED, List.of(ACCEPTED, REJECTED, CANCELLED),
            ACCEPTED, List.of(PREPARING, CANCELLED),
            PREPARING, List.of(READY),
            READY, List.of(PICKED_UP),
            PICKED_UP, List.of(DELIVERED));

    public boolean canMoveTo(OrderState next) {
        return NEXT.getOrDefault(this, List.of()).contains(next);
    }
}
