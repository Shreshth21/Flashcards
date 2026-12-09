package parkinglot.model;

public enum VehicleType {
    BIKE(SpotType.SMALL),
    CAR(SpotType.COMPACT),
    TRUCK(SpotType.LARGE);

    private final SpotType spotType;

    VehicleType(SpotType spotType) {
        this.spotType = spotType;
    }

    /** The spot size this vehicle needs. */
    public SpotType spotType() {
        return spotType;
    }
}
