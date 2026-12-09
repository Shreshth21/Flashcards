package hotel.model;

import java.time.LocalDate;

/** Check-in inclusive, check-out exclusive: the check-out day is free for the next guest. */
public record Stay(LocalDate checkIn, LocalDate checkOut) {
    public Stay {
        if (!checkOut.isAfter(checkIn)) throw new IllegalArgumentException("Check-out must be after check-in");
    }

    public boolean overlaps(Stay o) {
        return checkIn.isBefore(o.checkOut) && o.checkIn.isBefore(checkOut);
    }

    public long nights() {
        return checkIn.until(checkOut).getDays();
    }
}
