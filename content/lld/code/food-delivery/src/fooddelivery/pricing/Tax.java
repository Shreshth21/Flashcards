package fooddelivery.pricing;

public class Tax extends PriceDecorator {
    private final int percent;

    public Tax(Price inner, int percent) {
        super(inner);
        this.percent = percent;
    }

    protected long adjust(long running) {
        return running * percent / 100;
    }

    protected String label() {
        return "GST " + percent + "%";
    }
}
