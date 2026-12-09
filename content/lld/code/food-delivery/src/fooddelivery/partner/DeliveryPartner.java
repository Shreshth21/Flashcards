package fooddelivery.partner;

import java.util.concurrent.atomic.AtomicBoolean;
import fooddelivery.model.Location;

public class DeliveryPartner {
    private final String name;
    private final Location location;
    private final AtomicBoolean free = new AtomicBoolean(true);

    public DeliveryPartner(String name, Location location) {
        this.name = name;
        this.location = location;
    }

    public boolean tryAssign() {
        return free.compareAndSet(true, false);
    }

    public void release() {
        free.set(true);
    }

    public boolean isFree() {
        return free.get();
    }

    public String name() {
        return name;
    }

    public Location location() {
        return location;
    }
}
