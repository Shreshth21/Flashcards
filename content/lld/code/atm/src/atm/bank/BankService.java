package atm.bank;

/** The ATM depends on this interface, not on a network client: tests pass a fake bank. */
public interface BankService {
    boolean verifyPin(Card card, String pin);

    long balance(String account);

    /** Returns a transaction id, or null if funds are short. */
    String debit(String account, long paise);

    void reverse(String transactionId);
}
