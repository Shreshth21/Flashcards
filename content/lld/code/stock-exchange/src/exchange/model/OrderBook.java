package exchange.model;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/**
 * One symbol's book. Bids: highest price first; asks: lowest first; earliest first at the same price.
 * Only one thread touches a book (see MatchingEngine), so there are no locks here.
 */
public class OrderBook {
    private final String symbol;
    private final PriorityQueue<Order> bids = new PriorityQueue<>(Comparator.comparingLong((Order o) -> -o.price()).thenComparingLong(Order::seq));
    private final PriorityQueue<Order> asks = new PriorityQueue<>(Comparator.comparingLong(Order::price).thenComparingLong(Order::seq));
    private final Map<Long, Order> byId = new HashMap<>();

    public OrderBook(String symbol) {
        this.symbol = symbol;
    }

    /** Matches the order against the other side; whatever is left rests (limit) or is cancelled (market). */
    public List<Trade> submit(Order in) {
        List<Trade> trades = new ArrayList<>();
        PriorityQueue<Order> other = in.side() == Side.BUY ? asks : bids;
        while (in.remaining() > 0) {
            Order best = other.peek();
            if (best == null) break;
            if (!best.active()) { // cancelled earlier: removed lazily
                other.poll();
                continue;
            }
            boolean crosses = in.type() == OrderType.MARKET || (in.side() == Side.BUY ? best.price() <= in.price() : best.price() >= in.price());
            if (!crosses) break;
            long qty = Math.min(in.remaining(), best.remaining());
            in.fill(qty);
            best.fill(qty);
            // Trades happen at the resting order's price.
            trades.add(in.side() == Side.BUY ? new Trade(symbol, in.id(), best.id(), best.price(), qty) : new Trade(symbol, best.id(), in.id(), best.price(), qty));
            if (best.remaining() == 0) {
                other.poll();
                byId.remove(best.id());
            }
        }
        if (in.remaining() > 0) {
            if (in.type() == OrderType.MARKET) in.cancel();
            else {
                (in.side() == Side.BUY ? bids : asks).add(in);
                byId.put(in.id(), in);
            }
        }
        return trades;
    }

    public boolean cancel(long orderId) {
        Order o = byId.remove(orderId);
        if (o == null || !o.active()) return false;
        o.cancel();
        return true;
    }

    public String depth() {
        return "bids " + levels(bids) + " | asks " + levels(asks);
    }

    private static String levels(PriorityQueue<Order> side) {
        List<Order> live = new ArrayList<>(side.stream().filter(Order::active).toList());
        live.sort(side.comparator());
        Map<Long, Long> byPrice = new java.util.LinkedHashMap<>();
        for (Order o : live) byPrice.merge(o.price(), o.remaining(), Long::sum);
        StringBuilder sb = new StringBuilder("[");
        byPrice.forEach((p, q) -> sb.append(sb.length() > 1 ? ", " : "").append(q).append(" @ ₹").append(p / 100));
        return sb.append("]").toString();
    }
}
