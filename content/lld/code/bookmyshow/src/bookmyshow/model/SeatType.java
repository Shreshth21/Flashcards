package bookmyshow.model;

public enum SeatType {
    REGULAR(20_000), PREMIUM(35_000);

    private final long pricePaise;

    SeatType(long pricePaise) {
        this.pricePaise = pricePaise;
    }

    public long price() {
        return pricePaise;
    }
}
