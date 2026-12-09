package hotel.service;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import hotel.model.Booking;
import hotel.model.BookingState;
import hotel.model.Room;
import hotel.model.RoomType;
import hotel.model.Stay;
import hotel.pricing.PricingStrategy;

public class BookingService {
    private final List<Room> rooms;
    private final PricingStrategy pricing;
    private final ConcurrentHashMap<String, Booking> byRequestId = new ConcurrentHashMap<>();
    private final AtomicInteger ids = new AtomicInteger();

    public BookingService(List<Room> rooms, PricingStrategy pricing) {
        this.rooms = rooms;
        this.pricing = pricing;
    }

    public List<Room> search(RoomType type, Stay stay) {
        return rooms.stream().filter(r -> r.type() == type && r.isFree(stay)).toList();
    }

    /**
     * Idempotent: the client sends a requestId; a retry returns the same booking instead of a second one.
     * Tries each free room of the type until one locks in.
     */
    public Optional<Booking> book(String requestId, String guest, RoomType type, Stay stay) {
        Booking existing = byRequestId.get(requestId);
        if (existing != null) return Optional.of(existing);
        for (Room r : search(type, stay)) {
            Booking b = new Booking("H" + ids.incrementAndGet(), guest, r, stay, price(type, stay));
            if (r.tryBook(b)) {
                Booking winner = byRequestId.putIfAbsent(requestId, b);
                if (winner != null) {
                    r.remove(b); // the same request raced itself: keep the first
                    return Optional.of(winner);
                }
                return Optional.of(b);
            }
        }
        return Optional.empty();
    }

    public void cancel(Booking b) {
        b.moveTo(BookingState.CANCELLED);
        b.room().remove(b);
    }

    public long price(RoomType type, Stay stay) {
        long total = 0;
        for (var d = stay.checkIn(); d.isBefore(stay.checkOut()); d = d.plusDays(1)) total += pricing.nightly(type, d);
        return total;
    }
}
