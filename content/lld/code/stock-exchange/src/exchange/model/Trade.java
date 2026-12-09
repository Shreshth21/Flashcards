package exchange.model;

public record Trade(String symbol, long buyOrderId, long sellOrderId, long price, long quantity) {
    @Override
    public String toString() {
        return quantity + " @ ₹" + price / 100 + " (buy #" + buyOrderId + ", sell #" + sellOrderId + ")";
    }
}
