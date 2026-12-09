package bookmyshow.booking;

import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicInteger;
import bookmyshow.model.Show;

/** Hold seats, then pay, then confirm. Payment failure or an expired hold releases the seats. */
public class BookingService {
    private static final Duration HOLD = Duration.ofMinutes(5);
    private final PaymentService payments;
    private final Clock clock;
    private final AtomicInteger ids = new AtomicInteger();

    public BookingService(PaymentService payments, Clock clock) {
        this.payments = payments;
        this.clock = clock;
    }

    public Optional<Booking> hold(String user, Show show, List<String> seats) {
        String id = "B" + ids.incrementAndGet();
        if (!show.hold(seats, id, clock.instant(), HOLD)) return Optional.empty();
        return Optional.of(new Booking(id, user, show, seats, show.price(seats)));
    }

    public BookingState pay(Booking b) {
        if (!payments.charge(b.id(), b.amount())) {
            b.show().release(b.seats(), b.id(), clock.instant());
            b.moveTo(BookingState.CANCELLED);
        } else if (b.show().book(b.seats(), b.id(), clock.instant())) {
            b.moveTo(BookingState.CONFIRMED);
        } else {
            // Paid after the hold expired and someone else took a seat: refund.
            payments.refund(b.id(), b.amount());
            b.moveTo(BookingState.EXPIRED);
        }
        return b.state();
    }
}
