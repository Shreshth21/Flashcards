package fooddelivery.pricing;

/** Percentage off, capped. */
public class Coupon extends PriceDecorator {
    private final String code;
    private final int percent;
    private final long capPaise;

    public Coupon(Price inner, String code, int percent, long capPaise) {
        super(inner);
        this.code = code;
        this.percent = percent;
        this.capPaise = capPaise;
    }

    protected long adjust(long running) {
        return -Math.min(capPaise, running * percent / 100);
    }

    protected String label() {
        return "Coupon " + code;
    }
}
