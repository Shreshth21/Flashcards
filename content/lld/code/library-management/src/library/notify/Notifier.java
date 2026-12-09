package library.notify;

import library.model.Book;
import library.model.Member;

/** Tells a member their reserved book is ready (email, SMS…). */
public interface Notifier {
    void bookReady(Member member, Book book);
}
