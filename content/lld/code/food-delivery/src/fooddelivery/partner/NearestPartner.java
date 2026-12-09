package fooddelivery.partner;

import java.util.Comparator;
import java.util.List;
import fooddelivery.order.Order;

public class NearestPartner implements AssignmentStrategy {
    public List<DeliveryPartner> rank(Order order, List<DeliveryPartner> partners) {
        return partners.stream().filter(DeliveryPartner::isFree)
                .sorted(Comparator.comparingDouble(p -> p.location().distance(order.restaurant().location()))).toList();
    }
}
