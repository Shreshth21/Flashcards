package parkinglot.service;

/** How the exit gate takes money (cash, card, UPI). Kept behind an interface so it can be swapped or faked. */
public interface PaymentService {
    boolean pay(String ticketId, long amount);
}
