package fooddelivery.partner;

import java.util.List;
import fooddelivery.order.Order;

/** Which partner gets an order (Strategy): nearest free one, or one already heading that way. */
public interface AssignmentStrategy {
    List<DeliveryPartner> rank(Order order, List<DeliveryPartner> partners);
}
