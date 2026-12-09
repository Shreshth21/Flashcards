package bookmyshow;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.AtomicInteger;
import bookmyshow.booking.Booking;
import bookmyshow.booking.BookingService;
import bookmyshow.booking.PaymentService;
import bookmyshow.model.Seat;
import bookmyshow.model.SeatType;
import bookmyshow.model.Show;

/** Demo: 50 users race for overlapping seats; payment success, failure and refund. */
public class Main {
    public static void main(String[] args) throws Exception {
        List<Seat> layout = new ArrayList<>();
        for (int i = 1; i <= 10; i++) layout.add(new Seat("A" + i, i <= 8 ? SeatType.REGULAR : SeatType.PREMIUM));
        Show show = new Show("S1", "Interstellar", layout);
        List<String> updates = new ArrayList<>();
        show.addListener((s, seats, st) -> {
            synchronized (updates) {
                updates.add(seats + " " + st);
            }
        });
        AtomicInteger charges = new AtomicInteger();
        PaymentService payments = new PaymentService() {
            public boolean charge(String id, long amt) {
                return charges.incrementAndGet() % 3 != 0; // every third card is declined
            }

            public void refund(String id, long amt) {
                System.out.println("Refunded " + id);
            }
        };
        BookingService svc = new BookingService(payments, Clock.fixed(Instant.parse("2026-12-10T18:00:00Z"), ZoneOffset.UTC));

        ExecutorService pool = Executors.newFixedThreadPool(8);
        List<Future<Optional<Booking>>> tries = new ArrayList<>();
        for (int u = 0; u < 50; u++) {
            List<String> want = List.of("A" + (u % 9 + 1), "A" + (u % 9 + 2));
            String user = "user" + u;
            tries.add(pool.submit((Callable<Optional<Booking>>) () -> svc.hold(user, show, want)));
        }
        List<Booking> held = new ArrayList<>();
        for (Future<Optional<Booking>> f : tries) f.get().ifPresent(held::add);
        pool.shutdown();
        System.out.println("50 users tried to hold 2 seats each: " + held.size() + " got a hold");
        List<String> taken = held.stream().flatMap(b -> b.seats().stream()).sorted().toList();
        System.out.println("Seats held: " + taken + " (no seat twice: " + (taken.size() == taken.stream().distinct().count()) + ")");
        for (Booking b : held) System.out.println(b.id() + " " + b.seats() + " ₹" + b.amount() / 100 + " → " + svc.pay(b));
        System.out.println("Seat-map updates sent: " + updates.size());
        List<String> freed = held.stream().filter(b -> b.state().name().equals("CANCELLED")).flatMap(b -> b.seats().stream()).toList();
        Optional<Booking> retry = svc.hold("late-user", show, freed);
        System.out.println("Seats freed by a declined card " + freed + " can be held again: " + retry.isPresent());
    }
}
