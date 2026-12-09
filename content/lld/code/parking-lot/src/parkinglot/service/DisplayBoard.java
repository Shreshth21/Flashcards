package parkinglot.service;

import java.util.Map;
import parkinglot.model.SpotType;

/** The board at the entrance. An Observer of every floor. */
public class DisplayBoard implements FloorListener {
    @Override
    public void onChange(int floor, Map<SpotType, Integer> free) {
        System.out.println("  [board] floor " + floor + " free: " + free);
    }
}
