package lrucache;

/** A list node keeps its key, so evicting it can also remove it from the map. */
final class Node<K, V> {
    final K key;
    V value;
    Node<K, V> prev;
    Node<K, V> next;

    Node(K key, V value) {
        this.key = key;
        this.value = value;
    }
}
