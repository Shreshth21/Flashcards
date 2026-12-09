package parkinglot.service;

public class CashPayment implements PaymentService {
    @Override
    public boolean pay(String ticketId, long amount) {
        System.out.println("  paid Rs " + amount + " in cash for " + ticketId);
        return true;
    }
}
