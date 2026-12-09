package hotel;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import hotel.model.Booking;
import hotel.model.Room;
import hotel.model.RoomType;
import hotel.model.Stay;
import hotel.pricing.BasePricing;
import hotel.pricing.WeekendPricing;
import hotel.service.BookingService;

/** Demo: weekend pricing, a retried request, touching dates, and 20 guests racing for 2 suites. */
public class Main {
    public static void main(String[] args) throws Exception {
        List<Room> rooms = List.of(new Room("101", RoomType.DOUBLE), new Room("102", RoomType.DOUBLE), new Room("301", RoomType.SUITE), new Room("302", RoomType.SUITE));
        BookingService svc = new BookingService(rooms, new WeekendPricing(new BasePricing(Map.of(RoomType.SINGLE, 300_000L, RoomType.DOUBLE, 500_000L, RoomType.SUITE, 1_200_000L)), 25));
        Stay thuToSun = new Stay(LocalDate.of(2026, 12, 10), LocalDate.of(2026, 12, 13));

        Booking a = svc.book("req-ana", "Ana", RoomType.DOUBLE, thuToSun).orElseThrow();
        System.out.println("Ana: room " + a.room().number() + ", 3 nights (Fri and Sat +25%) = ₹" + a.price() / 100);
        Booking retry = svc.book("req-ana", "Ana", RoomType.DOUBLE, thuToSun).orElseThrow();
        System.out.println("Ana's app retries the same request: same booking? " + (retry == a));
        Stay next = new Stay(LocalDate.of(2026, 12, 13), LocalDate.of(2026, 12, 14));
        System.out.println("Room " + a.room().number() + " free from Ana's check-out day? " + a.room().isFree(next));

        Stay newYear = new Stay(LocalDate.of(2026, 12, 31), LocalDate.of(2027, 1, 2));
        ExecutorService pool = Executors.newFixedThreadPool(8);
        List<Future<Optional<Booking>>> results = new ArrayList<>();
        for (int g = 0; g < 20; g++) {
            String guest = "guest" + g;
            results.add(pool.submit(() -> svc.book("req-" + guest, guest, RoomType.SUITE, newYear)));
        }
        int won = 0;
        for (Future<Optional<Booking>> f : results) if (f.get().isPresent()) won++;
        pool.shutdown();
        System.out.println("20 guests race for 2 suites on New Year: " + won + " booked, " + (20 - won) + " told sold out");
    }
}
