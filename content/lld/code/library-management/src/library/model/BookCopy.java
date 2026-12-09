package library.model;

/** One physical item with a barcode. */
public class BookCopy {
    private final String barcode;
    private final Book book;
    private CopyStatus status = CopyStatus.AVAILABLE;
    private Member heldFor;

    public BookCopy(String barcode, Book book) {
        this.barcode = barcode;
        this.book = book;
    }

    public String barcode() {
        return barcode;
    }

    public Book book() {
        return book;
    }

    public CopyStatus status() {
        return status;
    }

    public Member heldFor() {
        return heldFor;
    }

    public void setStatus(CopyStatus status, Member heldFor) {
        this.status = status;
        this.heldFor = heldFor;
    }
}
