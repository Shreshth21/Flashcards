package hotel.pricing;

import java.time.LocalDate;
import hotel.model.RoomType;

/** Price of one night (Strategy); the total sums the nights. */
public interface PricingStrategy {
    long nightly(RoomType type, LocalDate night);
}
