package exchange.model;

/** Market data, accounts and the audit log hear every trade (Observer). */
public interface TradeListener {
    void onTrade(Trade t);
}
