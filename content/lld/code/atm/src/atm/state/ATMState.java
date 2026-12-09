package atm.state;

/** Each state allows only its own step: card, then PIN, then a transaction. */
public interface ATMState {
    void insertCard(atm.bank.Card card);

    void enterPin(String pin);

    void withdraw(int rupees);

    void eject();

    String name();
}
