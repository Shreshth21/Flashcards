package hotel.pricing;

import java.time.DayOfWeek;
import java.time.LocalDate;
import hotel.model.RoomType;

/** Wraps another strategy and adds a weekend surcharge (a decorator over the base price). */
public class WeekendPricing implements PricingStrategy {
    private final PricingStrategy inner;
    private final int percentUp;

    public WeekendPricing(PricingStrategy inner, int percentUp) {
        this.inner = inner;
        this.percentUp = percentUp;
    }

    public long nightly(RoomType type, LocalDate night) {
        long base = inner.nightly(type, night);
        DayOfWeek d = night.getDayOfWeek();
        return d == DayOfWeek.FRIDAY || d == DayOfWeek.SATURDAY ? base * (100 + percentUp) / 100 : base;
    }
}
