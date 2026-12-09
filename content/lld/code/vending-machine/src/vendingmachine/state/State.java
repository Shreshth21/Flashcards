package vendingmachine.state;

import vendingmachine.model.Coin;

/** Each state decides what every action means right now (State pattern). */
public interface State {
    void insert(Coin coin);

    void select(String slot);

    void cancel();

    String name();
}
