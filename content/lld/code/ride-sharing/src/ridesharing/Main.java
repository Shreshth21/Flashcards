package ridesharing;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import ridesharing.geo.LocationIndex;
import ridesharing.model.Driver;
import ridesharing.model.Location;
import ridesharing.model.Ride;
import ridesharing.service.RideService;
import ridesharing.strategy.NearestMatching;
import ridesharing.strategy.SurgePricing;

/** Demo: nearest driver, a full trip with surge, then 10 riders racing for 3 drivers. */
public class Main {
    public static void main(String[] args) throws Exception {
        LocationIndex index = new LocationIndex();
        Location mgRoad = new Location(12.9756, 77.6066), airport = new Location(13.1986, 77.7066);
        Driver d1 = new Driver("D1", 4.9, new Location(12.9800, 77.6100));
        Driver d2 = new Driver("D2", 4.6, new Location(12.9760, 77.6070));
        Driver d3 = new Driver("D3", 4.8, new Location(12.9300, 77.6200));
        for (Driver d : List.of(d1, d2, d3)) index.update(d, d.location());
        RideService svc = new RideService(index, new NearestMatching(), new SurgePricing(() -> 1.5));

        Ride ride = svc.request("ana", mgRoad, airport).orElseThrow();
        ride.addListener(r -> System.out.println("  Ana's app: ride " + r.id() + " is " + r.state()));
        System.out.println("Ana gets " + ride.driver().id() + " (nearest)");
        svc.start(ride);
        svc.complete(ride, 55);
        System.out.printf("Fare at 1.5× surge for %.0f km: ₹%d%n", mgRoad.km(airport), ride.fare() / 100);
        try {
            svc.start(ride);
        } catch (IllegalStateException e) {
            System.out.println("Refused: " + e.getMessage());
        }

        ExecutorService pool = Executors.newFixedThreadPool(10);
        List<Future<Optional<Ride>>> tries = new ArrayList<>();
        for (int i = 0; i < 10; i++) {
            String rider = "rider" + i;
            tries.add(pool.submit(() -> svc.request(rider, mgRoad, airport)));
        }
        List<String> assigned = new ArrayList<>();
        for (Future<Optional<Ride>> f : tries) f.get().ifPresent(r -> assigned.add(r.driver().id()));
        pool.shutdown();
        System.out.println("10 riders at once, 3 drivers (one now at the airport): matched " + assigned.size() + " → " + assigned.stream().sorted().toList());
    }
}
