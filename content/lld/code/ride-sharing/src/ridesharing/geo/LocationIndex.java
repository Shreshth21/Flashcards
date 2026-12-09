package ridesharing.geo;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import ridesharing.model.Driver;
import ridesharing.model.Location;

/** Drivers bucketed by grid cell (~1 km). A search looks at the rider's cell and its rings, widening until it finds some. */
public class LocationIndex {
    private static final double CELL = 0.01;
    private final ConcurrentHashMap<Long, Set<Driver>> cells = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<String, Long> cellOf = new ConcurrentHashMap<>();

    private static long key(int x, int y) {
        return ((long) x << 32) ^ (y & 0xffffffffL);
    }

    private static int cx(Location l) {
        return (int) Math.floor(l.lon() / CELL);
    }

    private static int cy(Location l) {
        return (int) Math.floor(l.lat() / CELL);
    }

    public void update(Driver d, Location l) {
        long k = key(cx(l), cy(l));
        Long old = cellOf.put(d.id(), k);
        if (old != null && old != k) cells.getOrDefault(old, Set.of()).remove(d);
        cells.computeIfAbsent(k, x -> ConcurrentHashMap.newKeySet()).add(d);
        d.moveTo(l);
    }

    /** Drivers in the cells within `ring` cells of the point (ring 1 = the 3×3 block around it). */
    public List<Driver> within(Location l, int ring) {
        int x = cx(l), y = cy(l);
        List<Driver> found = new ArrayList<>();
        for (int dx = -ring; dx <= ring; dx++)
            for (int dy = -ring; dy <= ring; dy++) found.addAll(cells.getOrDefault(key(x + dx, y + dy), Set.of()));
        return found;
    }
}
