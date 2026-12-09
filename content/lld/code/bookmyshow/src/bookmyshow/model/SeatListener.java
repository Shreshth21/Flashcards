package bookmyshow.model;

import java.util.List;

/** Open seat maps on other users' screens (Observer). */
public interface SeatListener {
    void onChange(String showId, List<String> seatIds, SeatStatus status);
}
