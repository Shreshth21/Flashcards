package atm.bank;

import java.util.HashMap;
import java.util.Map;

public class InMemoryBank implements BankService {
    private record Debit(String account, long paise) {
    }

    private final Map<String, Long> balances = new HashMap<>();
    private final Map<String, String> pins = new HashMap<>();
    private final Map<String, Debit> debits = new HashMap<>();
    private int nextTxn;

    public void open(Card card, String pin, long balancePaise) {
        pins.put(card.number(), pin);
        balances.put(card.account(), balancePaise);
    }

    public boolean verifyPin(Card card, String pin) {
        return pin.equals(pins.get(card.number()));
    }

    public long balance(String account) {
        return balances.get(account);
    }

    public String debit(String account, long paise) {
        if (balances.get(account) < paise) return null;
        balances.merge(account, -paise, Long::sum);
        String id = "T" + ++nextTxn;
        debits.put(id, new Debit(account, paise));
        return id;
    }

    /** Puts the money back; safe to call twice (the debit is removed the first time). */
    public void reverse(String txn) {
        Debit d = debits.remove(txn);
        if (d != null) balances.merge(d.account(), d.paise(), Long::sum);
    }
}
