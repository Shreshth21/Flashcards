package ratelimiter.clock;

/** Time is passed in, so tests move it by hand instead of sleeping. */
public interface Clock {
    long nanos();
}
