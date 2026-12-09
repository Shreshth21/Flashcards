package parkinglot.service;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.locks.ReentrantLock;
import parkinglot.model.Spot;
import parkinglot.model.SpotType;
import parkinglot.model.Vehicle;

/** Two gates can't take the same spot: taking and freeing happen under one lock per floor. */
public class ParkingFloor {
    private final int number;
    private final Map<SpotType, Deque<Spot>> free = new EnumMap<>(SpotType.class);
    private final ReentrantLock lock = new ReentrantLock();
    private final List<FloorListener> listeners = new CopyOnWriteArrayList<>();

    public ParkingFloor(int number, Map<SpotType, Integer> spots) {
        this.number = number;
        for (SpotType type : SpotType.values()) {
            Deque<Spot> q = new ArrayDeque<>();
            for (int i = 1; i <= spots.getOrDefault(type, 0); i++) {
                q.add(new Spot(number + "-" + type.name().charAt(0) + i, type, number));
            }
            free.put(type, q);
        }
    }

    public int number() {
        return number;
    }

    public void addListener(FloorListener listener) {
        listeners.add(listener);
    }

    public Optional<Spot> assign(Vehicle vehicle) {
        Spot spot;
        lock.lock();
        try {
            spot = free.get(vehicle.spotType()).poll();
            if (spot == null) return Optional.empty();
            spot.occupy(vehicle);
        } finally {
            lock.unlock();
        }
        notifyListeners();
        return Optional.of(spot);
    }

    public void release(Spot spot) {
        lock.lock();
        try {
            spot.free();
            free.get(spot.type()).add(spot);
        } finally {
            lock.unlock();
        }
        notifyListeners();
    }

    public Map<SpotType, Integer> freeCounts() {
        lock.lock();
        try {
            Map<SpotType, Integer> counts = new EnumMap<>(SpotType.class);
            free.forEach((type, q) -> counts.put(type, q.size()));
            return counts;
        } finally {
            lock.unlock();
        }
    }

    // Listeners are called outside the lock, so a slow display can't block the gates.
    private void notifyListeners() {
        Map<SpotType, Integer> counts = freeCounts();
        for (FloorListener l : new ArrayList<>(listeners)) l.onChange(number, counts);
    }
}
