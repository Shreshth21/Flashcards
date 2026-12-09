package lrucache;

/** Most recent at the head. Dummy head and tail mean no null checks at the ends. */
final class DoublyLinkedList<K, V> {
    private final Node<K, V> head = new Node<>(null, null);
    private final Node<K, V> tail = new Node<>(null, null);

    DoublyLinkedList() {
        head.next = tail;
        tail.prev = head;
    }

    void addFirst(Node<K, V> n) {
        n.next = head.next;
        n.prev = head;
        head.next.prev = n;
        head.next = n;
    }

    void remove(Node<K, V> n) {
        n.prev.next = n.next;
        n.next.prev = n.prev;
    }

    void moveToFront(Node<K, V> n) {
        remove(n);
        addFirst(n);
    }

    Node<K, V> removeLast() {
        if (tail.prev == head) return null;
        Node<K, V> last = tail.prev;
        remove(last);
        return last;
    }

    String keys() {
        StringBuilder sb = new StringBuilder("[");
        for (Node<K, V> n = head.next; n != tail; n = n.next) sb.append(n.key).append(n.next == tail ? "" : ", ");
        return sb.append("]").toString();
    }
}
