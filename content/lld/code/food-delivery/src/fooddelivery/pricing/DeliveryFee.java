package fooddelivery.pricing;

/** Free above a threshold. */
public class DeliveryFee extends PriceDecorator {
    private final long fee;
    private final long freeAbove;

    public DeliveryFee(Price inner, long fee, long freeAbove) {
        super(inner);
        this.fee = fee;
        this.freeAbove = freeAbove;
    }

    protected long adjust(long running) {
        return running >= freeAbove ? 0 : fee;
    }

    protected String label() {
        return "Delivery";
    }
}
