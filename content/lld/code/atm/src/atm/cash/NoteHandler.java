package atm.cash;

import java.util.Map;

/**
 * Chain of responsibility: each handler gives as many of its notes as fit and passes the rest on.
 * plan() only works out the notes; take() removes them once the bank has approved.
 */
public class NoteHandler {
    private final int value;
    private int count;
    private NoteHandler next;

    public NoteHandler(int value, int count) {
        this.value = value;
        this.count = count;
    }

    public NoteHandler then(NoteHandler next) {
        this.next = next;
        return next;
    }

    /** Fills `out` with notes per value; returns what could not be paid. */
    public int plan(int amount, Map<Integer, Integer> out) {
        int n = Math.min(amount / value, count);
        if (n > 0) out.put(value, n);
        int rest = amount - n * value;
        return next == null || rest == 0 ? rest : next.plan(rest, out);
    }

    public void take(Map<Integer, Integer> notes) {
        count -= notes.getOrDefault(value, 0);
        if (next != null) next.take(notes);
    }
}
