package vendingmachine;

import vendingmachine.model.Coin;
import vendingmachine.model.CoinBox;
import vendingmachine.model.Inventory;
import vendingmachine.model.Product;

/** Demo: choosing before paying, a sale with change, a cancel, and a sale refused for lack of change. */
public class Main {
    public static void main(String[] args) {
        Inventory inv = new Inventory();
        inv.stock("A1", new Product("Chips", 1800), 2);
        inv.stock("A2", new Product("Juice", 3500), 1);
        CoinBox box = new CoinBox();
        box.add(Coin.FIVE, 2);
        box.add(Coin.ONE, 3);
        VendingMachine vm = new VendingMachine(inv, box);

        System.out.println("Select before paying:");
        vm.select("A1");

        System.out.println("Pay ₹20 + ₹20 for ₹35 juice:");
        vm.insert(Coin.TWENTY);
        vm.insert(Coin.TWENTY);
        vm.select("A2");

        System.out.println("Insert ₹10, then cancel:");
        vm.insert(Coin.TEN);
        vm.cancel();

        System.out.println("Out of ₹1 and ₹2 coins, pay ₹20 for ₹18 chips:");
        box.take(java.util.List.of(Coin.ONE, Coin.ONE, Coin.ONE));
        vm.insert(Coin.TWENTY);
        vm.select("A1");
        System.out.println("State now: " + vm.stateName());
    }
}
