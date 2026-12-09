package hotel.model;

import java.time.LocalDate;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Bookings sorted by check-in, so a clash check only looks at neighbours: O(log n).
 * Check-and-add happens under this room's lock, so two guests can't both get it.
 */
public class Room {
    private final String number;
    private final RoomType type;
    private final TreeMap<LocalDate, Booking> bookings = new TreeMap<>();
    private final ReentrantLock lock = new ReentrantLock();

    public Room(String number, RoomType type) {
        this.number = number;
        this.type = type;
    }

    public String number() {
        return number;
    }

    public RoomType type() {
        return type;
    }

    public boolean isFree(Stay stay) {
        lock.lock();
        try {
            return clash(stay) == null;
        } finally {
            lock.unlock();
        }
    }

    public boolean tryBook(Booking b) {
        lock.lock();
        try {
            if (clash(b.stay()) != null) return false;
            bookings.put(b.stay().checkIn(), b);
            return true;
        } finally {
            lock.unlock();
        }
    }

    public void remove(Booking b) {
        lock.lock();
        try {
            bookings.remove(b.stay().checkIn(), b);
        } finally {
            lock.unlock();
        }
    }

    // Only the last booking starting before our check-out can overlap us.
    private Booking clash(Stay stay) {
        Map.Entry<LocalDate, Booking> before = bookings.lowerEntry(stay.checkOut());
        return before != null && before.getValue().stay().overlaps(stay) ? before.getValue() : null;
    }
}
