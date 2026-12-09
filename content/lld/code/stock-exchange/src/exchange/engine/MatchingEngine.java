package exchange.engine;

import java.util.List;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Consumer;
import exchange.model.Order;
import exchange.model.OrderBook;
import exchange.model.OrderType;
import exchange.model.Side;
import exchange.model.Trade;
import exchange.model.TradeListener;

/**
 * Sequencer + one thread per symbol. Every order gets a global sequence number, then waits in its symbol's
 * queue; only that symbol's thread ever touches its book (even to read it). Matching per symbol is strictly
 * ordered; different symbols run in parallel.
 */
public class MatchingEngine {
    private final AtomicLong sequence = new AtomicLong();
    private final AtomicLong ids = new AtomicLong();
    private final Map<String, BlockingQueue<Consumer<OrderBook>>> queues = new ConcurrentHashMap<>();
    private final List<TradeListener> listeners = new CopyOnWriteArrayList<>();
    private final List<String> eventLog = new CopyOnWriteArrayList<>();

    public MatchingEngine(List<String> symbols) {
        for (String s : symbols) {
            BlockingQueue<Consumer<OrderBook>> q = new LinkedBlockingQueue<>();
            queues.put(s, q);
            OrderBook book = new OrderBook(s);
            Thread t = new Thread(() -> loop(q, book), "book-" + s);
            t.setDaemon(true);
            t.start();
        }
    }

    public void addListener(TradeListener l) {
        listeners.add(l);
    }

    public CompletableFuture<List<Trade>> place(String trader, String symbol, Side side, OrderType type, long price, long qty) {
        Order o = new Order(ids.incrementAndGet(), trader, symbol, side, type, price, qty, sequence.incrementAndGet());
        eventLog.add(o.seq() + " NEW #" + o.id()); // the sequenced input: replaying it rebuilds the same book
        CompletableFuture<List<Trade>> done = new CompletableFuture<>();
        queues.get(symbol).add(book -> {
            List<Trade> trades = book.submit(o);
            for (Trade t : trades) for (TradeListener l : listeners) l.onTrade(t);
            done.complete(trades);
        });
        return done;
    }

    public CompletableFuture<Boolean> cancel(String symbol, long orderId) {
        eventLog.add(sequence.incrementAndGet() + " CANCEL #" + orderId);
        CompletableFuture<Boolean> done = new CompletableFuture<>();
        queues.get(symbol).add(book -> done.complete(book.cancel(orderId)));
        return done;
    }

    public String depth(String symbol) {
        CompletableFuture<String> f = new CompletableFuture<>();
        queues.get(symbol).add(book -> f.complete(book.depth()));
        return f.join();
    }

    private void loop(BlockingQueue<Consumer<OrderBook>> q, OrderBook book) {
        try {
            while (true) q.take().accept(book);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    public long lastOrderId() {
        return ids.get();
    }

    public int eventsLogged() {
        return eventLog.size();
    }
}
