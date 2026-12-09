package lrucache;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.locks.ReentrantLock;

/**
 * O(1) get and put: the map finds a node, the list keeps usage order.
 * get also reorders the list, so it takes the same lock as put (a read-write lock wouldn't help).
 */
public class LRUCache<K, V> implements Cache<K, V> {
    private final int capacity;
    private final Map<K, Node<K, V>> map = new HashMap<>();
    private final DoublyLinkedList<K, V> list = new DoublyLinkedList<>();
    private final ReentrantLock lock = new ReentrantLock();

    public LRUCache(int capacity) {
        if (capacity <= 0) throw new IllegalArgumentException("capacity must be positive");
        this.capacity = capacity;
    }

    public Optional<V> get(K key) {
        lock.lock();
        try {
            Node<K, V> n = map.get(key);
            if (n == null) return Optional.empty();
            list.moveToFront(n);
            return Optional.of(n.value);
        } finally {
            lock.unlock();
        }
    }

    public void put(K key, V value) {
        lock.lock();
        try {
            Node<K, V> n = map.get(key);
            if (n != null) {
                n.value = value;
                list.moveToFront(n);
                return;
            }
            if (map.size() == capacity) {
                Node<K, V> evicted = list.removeLast();
                map.remove(evicted.key);
            }
            n = new Node<>(key, value);
            list.addFirst(n);
            map.put(key, n);
        } finally {
            lock.unlock();
        }
    }

    public int size() {
        lock.lock();
        try {
            return map.size();
        } finally {
            lock.unlock();
        }
    }

    /** Keys from most to least recently used (for the demo). */
    public String order() {
        lock.lock();
        try {
            return list.keys();
        } finally {
            lock.unlock();
        }
    }
}
