package bookmyshow.booking;

public interface PaymentService {
    boolean charge(String bookingId, long amountPaise);

    void refund(String bookingId, long amountPaise);
}
