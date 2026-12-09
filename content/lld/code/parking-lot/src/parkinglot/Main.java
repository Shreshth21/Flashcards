package parkinglot;

import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import parkinglot.model.SpotType;
import parkinglot.model.Ticket;
import parkinglot.model.VehicleFactory;
import parkinglot.model.VehicleType;
import parkinglot.service.CashPayment;
import parkinglot.service.DisplayBoard;
import parkinglot.service.Gate;
import parkinglot.service.ParkingFloor;
import parkinglot.service.ParkingLot;
import parkinglot.strategy.HourlyPricing;
import parkinglot.strategy.NearestSpotStrategy;

/** Demo: park, a race between two gates for the last spot, then exit and pay. */
public class Main {
    public static void main(String[] args) throws Exception {
        DisplayBoard board = new DisplayBoard();
        ParkingFloor ground = new ParkingFloor(0, Map.of(SpotType.SMALL, 1, SpotType.COMPACT, 2, SpotType.LARGE, 1));
        ParkingFloor first = new ParkingFloor(1, Map.of(SpotType.COMPACT, 1));
        ground.addListener(board);
        first.addListener(board);

        ParkingLot lot = new ParkingLot(List.of(ground, first), new NearestSpotStrategy(),
                new HourlyPricing(Map.of(VehicleType.BIKE, 20L, VehicleType.CAR, 50L, VehicleType.TRUCK, 100L)),
                new CashPayment());
        Gate north = new Gate("North", lot);
        Gate south = new Gate("South", lot);
        Instant nine = Instant.parse("2026-12-10T09:00:00Z");

        System.out.println("-- Morning arrivals");
        Ticket car = north.enter(VehicleFactory.create(VehicleType.CAR, "KA01AB1234"), nine).orElseThrow();
        north.enter(VehicleFactory.create(VehicleType.BIKE, "KA02CD5678"), nine);
        Ticket truck = south.enter(VehicleFactory.create(VehicleType.TRUCK, "KA03EF9012"), nine).orElseThrow();
        north.enter(VehicleFactory.create(VehicleType.CAR, "KA04GH3456"), nine);

        System.out.println("-- Two gates race for the last compact spot");
        CountDownLatch go = new CountDownLatch(1);
        ExecutorService pool = Executors.newFixedThreadPool(2);
        Future<Optional<Ticket>> a = pool.submit(() -> { go.await(); return north.enter(VehicleFactory.create(VehicleType.CAR, "KA05IJ7890"), nine); });
        Future<Optional<Ticket>> b = pool.submit(() -> { go.await(); return south.enter(VehicleFactory.create(VehicleType.CAR, "KA06KL1122"), nine); });
        go.countDown();
        int parked = (a.get().isPresent() ? 1 : 0) + (b.get().isPresent() ? 1 : 0);
        pool.shutdown();
        System.out.println("Cars parked in the race: " + parked + " (never 2)");

        System.out.println("-- Evening exits");
        north.exit(car, nine.plus(Duration.ofMinutes(130)));
        south.exit(truck, nine.plus(Duration.ofMinutes(40)));
    }
}
