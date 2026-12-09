package lrucache;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/** Demo: evictions in LRU order, then many threads hammering the cache. */
public class Main {
    public static void main(String[] args) throws InterruptedException {
        LRUCache<String, Integer> cache = new LRUCache<>(3);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.put("c", 3);
        System.out.println("After a, b, c: " + cache.order());
        cache.get("a");
        System.out.println("After get(a): " + cache.order());
        cache.put("d", 4);
        System.out.println("After put(d), b was least recent and is evicted: " + cache.order());
        System.out.println("get(b) = " + cache.get("b").map(String::valueOf).orElse("miss"));

        LRUCache<Integer, Integer> shared = new LRUCache<>(100);
        ExecutorService pool = Executors.newFixedThreadPool(8);
        for (int t = 0; t < 8; t++) {
            int seed = t;
            pool.submit(() -> {
                for (int i = 0; i < 10_000; i++) {
                    int k = (i * 31 + seed) % 500;
                    if (shared.get(k).isEmpty()) shared.put(k, k);
                }
            });
        }
        pool.shutdown();
        pool.awaitTermination(30, TimeUnit.SECONDS);
        System.out.println("8 threads, 80,000 operations: size stays at capacity = " + shared.size());
    }
}
