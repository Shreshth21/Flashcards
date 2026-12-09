package hotel.pricing;

import java.time.LocalDate;
import java.util.Map;
import hotel.model.RoomType;

public class BasePricing implements PricingStrategy {
    private final Map<RoomType, Long> rates;

    public BasePricing(Map<RoomType, Long> rates) {
        this.rates = rates;
    }

    public long nightly(RoomType type, LocalDate night) {
        return rates.get(type);
    }
}
