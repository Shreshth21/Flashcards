package atm;

import java.util.Map;
import java.util.function.Predicate;
import atm.bank.BankService;
import atm.bank.Card;
import atm.cash.NoteHandler;
import atm.state.ATMState;
import atm.state.AuthenticatedState;
import atm.state.DispensingState;
import atm.state.HasCardState;
import atm.state.IdleState;

public final class ATM {
    private final BankService bank;
    private final NoteHandler cash;
    private final Predicate<Map<Integer, Integer>> hardware;
    private final ATMState idle = new IdleState(this);
    private final ATMState hasCard = new HasCardState(this);
    private final ATMState authenticated = new AuthenticatedState(this);
    private final ATMState dispensing = new DispensingState(this);
    private ATMState state = idle;
    private Card card;

    /** hardware: pretends to push notes out; returns false on a jam. */
    public ATM(BankService bank, NoteHandler cash, Predicate<Map<Integer, Integer>> hardware) {
        this.bank = bank;
        this.cash = cash;
        this.hardware = hardware;
    }

    public void insertCard(Card c) {
        state.insertCard(c);
    }

    public void enterPin(String pin) {
        state.enterPin(pin);
    }

    public void withdraw(int rupees) {
        state.withdraw(rupees);
    }

    public void eject() {
        state.eject();
    }

    // For the states
    public void setState(ATMState s) {
        state = s;
    }

    public ATMState idle() {
        return idle;
    }

    public ATMState hasCard() {
        return hasCard;
    }

    public ATMState authenticated() {
        return authenticated;
    }

    public ATMState dispensing() {
        return dispensing;
    }

    public BankService bank() {
        return bank;
    }

    public NoteHandler cash() {
        return cash;
    }

    public Card card() {
        return card;
    }

    public void setCard(Card c) {
        card = c;
    }

    public boolean hardwareDispense(Map<Integer, Integer> notes) {
        return hardware.test(notes);
    }

    public void ejectCard() {
        card = null;
        state = idle;
    }

    public void show(String msg) {
        System.out.println("  [" + state.name() + "] " + msg);
    }
}
