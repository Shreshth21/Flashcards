package library.model;

import java.util.ArrayDeque;
import java.util.Deque;

/** The title. Search works on books; lending works on copies. Holds the reservation queue. */
public class Book {
    private final String isbn;
    private final String title;
    private final String author;
    private final Deque<Member> reservations = new ArrayDeque<>();

    public Book(String isbn, String title, String author) {
        this.isbn = isbn;
        this.title = title;
        this.author = author;
    }

    public String isbn() {
        return isbn;
    }

    public String title() {
        return title;
    }

    public String author() {
        return author;
    }

    public Deque<Member> reservations() {
        return reservations;
    }
}
