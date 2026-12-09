package exchange.model;

public class Order {
    private final long id;
    private final String trader;
    private final String symbol;
    private final Side side;
    private final OrderType type;
    private final long price; // paise; ignored for MARKET
    private final long quantity;
    private final long seq; // arrival order: earlier wins at the same price
    private long filled;
    private OrderStatus status = OrderStatus.OPEN;

    public Order(long id, String trader, String symbol, Side side, OrderType type, long price, long quantity, long seq) {
        this.id = id;
        this.trader = trader;
        this.symbol = symbol;
        this.side = side;
        this.type = type;
        this.price = price;
        this.quantity = quantity;
        this.seq = seq;
    }

    public long remaining() {
        return quantity - filled;
    }

    void fill(long qty) {
        filled += qty;
        status = remaining() == 0 ? OrderStatus.FILLED : OrderStatus.PARTIALLY_FILLED;
    }

    void cancel() {
        status = OrderStatus.CANCELLED;
    }

    public boolean active() {
        return status == OrderStatus.OPEN || status == OrderStatus.PARTIALLY_FILLED;
    }

    public long id() {
        return id;
    }

    public String trader() {
        return trader;
    }

    public String symbol() {
        return symbol;
    }

    public Side side() {
        return side;
    }

    public OrderType type() {
        return type;
    }

    public long price() {
        return price;
    }

    public long seq() {
        return seq;
    }

    public OrderStatus status() {
        return status;
    }
}
