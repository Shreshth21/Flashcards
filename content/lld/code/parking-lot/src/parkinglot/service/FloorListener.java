package parkinglot.service;

import java.util.Map;
import parkinglot.model.SpotType;

/** Observer: told whenever a floor's free spots change. */
public interface FloorListener {
    void onChange(int floor, Map<SpotType, Integer> free);
}
