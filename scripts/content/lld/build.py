"""
LLD deck content: content/lld/chapters/<slug>.json and content/lld/drill.json.

Run from the repo root:  python3 scripts/content/lld/build.py
The Parking lot solution lives in content/lld/code/parking-lot/src (compile and run it with the
command in RUN below); this script copies those files into the problem's JSON.
"""
import json
import os

from lldlib import OUT, ROOT, pattern, uses, write
import problems_easy  # noqa: F401  (each problem registers the patterns it uses)
import problems_medium  # noqa: F401
import problems_hard  # noqa: F401


def steps(base, captions):
    """A step-through flow: step 0 shows the whole picture, then one hop per caption."""
    out = [{'caption': captions[0], 'panels': [dict(base, current=0)]}]
    for i, c in enumerate(captions[1:], start=1):
        out.append({'caption': c, 'panels': [dict(base, current=i)]})
    return out


# ---------------------------------------------------------------- Parking lot
SRC = os.path.join(ROOT, 'content/lld/code/parking-lot/src')
RUN = 'javac -d out $(find src -name "*.java") && java -cp out parkinglot.Main'
KEY = {
    'parkinglot/service/ParkingFloor.java': 'Thread-safe spot assignment: one lock per floor',
    'parkinglot/strategy/NearestSpotStrategy.java': 'Which spot a vehicle gets (Strategy)',
    'parkinglot/service/ParkingLot.java': 'Park and exit; exit frees a spot only once',
}
ORDER = ['parkinglot/service/ParkingFloor.java', 'parkinglot/strategy/NearestSpotStrategy.java', 'parkinglot/service/ParkingLot.java']
files = []
for dirpath, _, names in os.walk(SRC):
    for n in names:
        if n.endswith('.java'):
            full = os.path.join(dirpath, n)
            rel = os.path.relpath(full, SRC)
            with open(full) as f:
                code = f.read().rstrip('\n')
            files.append({'path': rel.replace('parkinglot/', '', 1), 'code': code, **({'about': KEY[rel], 'key': True} if rel in KEY else {}), '_rel': rel})
files.sort(key=lambda f: (ORDER.index(f['_rel']) if f['_rel'] in ORDER else 99, f['path'].count('/') == 0, f['path']))
for f in files:
    del f['_rel']

vehicles = {
    'kind': 'classes', 'width': 340, 'height': 310, 'label': 'vehicles',
    'classes': [
        {'id': 'vehicle', 'name': 'Vehicle', 'stereo': 'abstract', 'fields': ['plate'], 'methods': ['type()', 'spotType()'], 'x': 90, 'y': 8, 'w': 130},
        {'id': 'vtype', 'name': 'VehicleType', 'stereo': 'enum', 'fields': ['BIKE', 'CAR', 'TRUCK'], 'x': 244, 'y': 8, 'w': 92},
        {'id': 'car', 'name': 'Car', 'methods': ['type(): CAR'], 'x': 6, 'y': 150, 'w': 100},
        {'id': 'bike', 'name': 'Bike', 'methods': ['type(): BIKE'], 'x': 120, 'y': 150, 'w': 100},
        {'id': 'truck', 'name': 'Truck', 'methods': ['type(): TRUCK'], 'x': 234, 'y': 150, 'w': 102},
        {'id': 'factory', 'name': 'VehicleFactory', 'methods': ['create(type, plate)'], 'x': 95, 'y': 250, 'w': 150},
    ],
    'relations': [
        {'from': 'car', 'to': 'vehicle', 'kind': 'extends', 'points': [[56, 150], [56, 126], [155, 126], [155, 102]]},
        {'from': 'bike', 'to': 'vehicle', 'kind': 'extends', 'points': [[170, 150], [170, 126], [155, 126], [155, 102]]},
        {'from': 'truck', 'to': 'vehicle', 'kind': 'extends', 'points': [[285, 150], [285, 126], [155, 126], [155, 102]]},
        {'from': 'vehicle', 'to': 'vtype', 'kind': 'uses', 'points': [[220, 50], [244, 50]]},
        {'from': 'factory', 'to': 'bike', 'kind': 'uses', 'label': 'creates', 'points': [[170, 250], [170, 196]]},
    ],
}
lot = {
    'kind': 'classes', 'width': 340, 'height': 400, 'label': 'the lot, its floors and tickets',
    'classes': [
        {'id': 'gate', 'name': 'Gate', 'methods': ['enter(v, now)', 'exit(t, now)'], 'x': 6, 'y': 8, 'w': 112},
        {'id': 'lot', 'name': 'ParkingLot', 'fields': ['floors', 'active tickets'], 'methods': ['park(v, now)', 'exit(id, now)'], 'x': 150, 'y': 8, 'w': 184},
        {'id': 'ticket', 'name': 'Ticket', 'fields': ['id, entryTime', 'vehicle', 'spot'], 'x': 6, 'y': 150, 'w': 120},
        {'id': 'floor', 'name': 'ParkingFloor', 'fields': ['free spots by type', 'lock'], 'methods': ['assign(v)', 'release(spot)'], 'x': 150, 'y': 150, 'w': 184},
        {'id': 'spot', 'name': 'Spot', 'fields': ['id, type, floor'], 'methods': ['occupy(v)', 'free()'], 'x': 190, 'y': 300, 'w': 144},
    ],
    'relations': [
        {'from': 'gate', 'to': 'lot', 'kind': 'uses', 'points': [[118, 40], [150, 40]]},
        {'from': 'lot', 'to': 'floor', 'kind': 'has', 'label': '1..*', 'points': [[262, 102], [262, 150]]},
        {'from': 'lot', 'to': 'ticket', 'kind': 'has', 'points': [[175, 102], [175, 124], [66, 124], [66, 150]]},
        {'from': 'floor', 'to': 'spot', 'kind': 'has', 'label': '1..*', 'points': [[262, 244], [262, 300]]},
        {'from': 'ticket', 'to': 'spot', 'kind': 'uses', 'points': [[66, 222], [66, 330], [190, 330]]},
    ],
}
strategies = {
    'kind': 'classes', 'width': 340, 'height': 320, 'label': 'what can be swapped',
    'classes': [
        {'id': 'alloc', 'name': 'SpotAllocationStrategy', 'stereo': 'interface', 'methods': ['allocate(floors, v)'], 'x': 6, 'y': 8, 'w': 200},
        {'id': 'nearest', 'name': 'NearestSpotStrategy', 'methods': ['allocate(floors, v)'], 'x': 6, 'y': 100, 'w': 200},
        {'id': 'pricing', 'name': 'PricingStrategy', 'stereo': 'interface', 'methods': ['fee(ticket, exit)'], 'x': 6, 'y': 172, 'w': 200},
        {'id': 'hourly', 'name': 'HourlyPricing', 'fields': ['ratePerHour'], 'methods': ['fee(ticket, exit)'], 'x': 6, 'y': 262, 'w': 200},
        {'id': 'listener', 'name': 'FloorListener', 'stereo': 'interface', 'methods': ['onChange(…)'], 'x': 220, 'y': 8, 'w': 116},
        {'id': 'board', 'name': 'DisplayBoard', 'methods': ['onChange(…)'], 'x': 220, 'y': 100, 'w': 116},
        {'id': 'payment', 'name': 'PaymentService', 'stereo': 'interface', 'methods': ['pay(id, amount)'], 'x': 220, 'y': 172, 'w': 116},
        {'id': 'cash', 'name': 'CashPayment', 'methods': ['pay(id, amount)'], 'x': 220, 'y': 262, 'w': 116},
    ],
    'relations': [
        {'from': 'nearest', 'to': 'alloc', 'kind': 'implements', 'points': [[106, 100], [106, 66]]},
        {'from': 'hourly', 'to': 'pricing', 'kind': 'implements', 'points': [[106, 262], [106, 230]]},
        {'from': 'board', 'to': 'listener', 'kind': 'implements', 'points': [[278, 100], [278, 66]]},
        {'from': 'cash', 'to': 'payment', 'kind': 'implements', 'points': [[278, 262], [278, 230]]},
    ],
}
park_flow = {
    'kind': 'flow', 'width': 340, 'height': 300, 'label': 'park a car',
    'nodes': [
        {'id': 'gate', 'label': 'Gate', 'x': 70, 'y': 36, 'w': 110, 'shape': 'client'},
        {'id': 'lot', 'label': 'ParkingLot', 'x': 70, 'y': 148, 'w': 110},
        {'id': 'strat', 'label': 'Allocation strategy', 'x': 250, 'y': 148, 'w': 150},
        {'id': 'floor', 'label': 'ParkingFloor', 'x': 250, 'y': 258, 'w': 130},
        {'id': 'board', 'label': 'DisplayBoard', 'x': 70, 'y': 258, 'w': 120},
    ],
    'hops': [
        {'n': 1, 'from': 'gate', 'to': 'lot'},
        {'n': 2, 'from': 'lot', 'to': 'strat'},
        {'n': 3, 'from': 'strat', 'to': 'floor'},
        {'n': 4, 'from': 'floor', 'to': 'floor', 'note': 'lock'},
        {'n': 5, 'from': 'floor', 'to': 'board'},
        {'n': 6, 'from': 'strat', 'to': 'lot', 'reply': True},
        {'n': 7, 'from': 'lot', 'to': 'lot', 'note': 'ticket'},
        {'n': 8, 'from': 'lot', 'to': 'gate', 'reply': True},
    ],
}
exit_flow = {
    'kind': 'flow', 'width': 340, 'height': 300, 'label': 'exit and pay',
    'nodes': [
        {'id': 'gate', 'label': 'Gate', 'x': 70, 'y': 36, 'w': 110, 'shape': 'client'},
        {'id': 'lot', 'label': 'ParkingLot', 'x': 70, 'y': 148, 'w': 110},
        {'id': 'pricing', 'label': 'PricingStrategy', 'x': 250, 'y': 60, 'w': 140},
        {'id': 'pay', 'label': 'PaymentService', 'x': 250, 'y': 148, 'w': 140},
        {'id': 'floor', 'label': 'ParkingFloor', 'x': 70, 'y': 258, 'w': 120},
        {'id': 'board', 'label': 'DisplayBoard', 'x': 250, 'y': 258, 'w': 120},
    ],
    'hops': [
        {'n': 1, 'from': 'gate', 'to': 'lot'},
        {'n': 2, 'from': 'lot', 'to': 'pricing'},
        {'n': 3, 'from': 'pricing', 'to': 'lot', 'reply': True},
        {'n': 4, 'from': 'lot', 'to': 'pay'},
        {'n': 5, 'from': 'lot', 'to': 'lot', 'note': 'remove'},
        {'n': 6, 'from': 'lot', 'to': 'floor'},
        {'n': 7, 'from': 'floor', 'to': 'board'},
        {'n': 8, 'from': 'lot', 'to': 'gate', 'reply': True},
    ],
}

write('parking-lot', {
    'slug': 'parking-lot',
    'title': 'Parking lot',
    'kind': 'design',
    'blurb': 'Floors of typed spots, tickets at entry, hourly fees at exit, and gates racing for the last spot.',
    'readMinutes': 6,
    'askFirst': [
        {'q': 'Which vehicle types are there, and do they need different spots?', 'why': 'Sets your Vehicle and Spot classes, and whether a bike may take a car spot.'},
        {'q': 'How many gates work at the same time?', 'why': 'More than one means two gates can race for a spot, so taking a spot must be atomic.'},
        {'q': 'How is the fee charged: flat, hourly, by vehicle type?', 'why': 'Tells you pricing will change, so it goes behind a PricingStrategy.'},
        {'q': 'Should free spots show on a display board?', 'why': 'Adds an Observer: floors tell the board about every change.'},
        {'q': 'Are reservations, EV charging and lost tickets in scope?', 'why': 'Agree what to skip, so the 90 minutes go to the core: park, exit, pay.'},
    ],
    'recap': [
        {'heading': 'The problem', 'body': ['A lot with several floors. Bikes, cars and trucks each need a spot of their size. A ticket is issued at entry; at exit the stay is charged by the hour and the spot is freed. Several gates run at once.']},
        {'heading': 'Core classes', 'bullets': [
            'Vehicle (abstract) with Car, Bike, Truck; each has a VehicleType, which says which spot size it needs.',
            'Spot: id, size, floor; occupy and free.',
            'ParkingFloor: its free spots by size, and the lock that hands them out.',
            'Ticket: vehicle, spot and entry time.',
            'ParkingLot: park() and exit(); keeps the active tickets.',
            'Gate: calls the lot; many run at once.',
        ]},
        {'heading': 'Key decisions', 'bullets': [
            'Spot choice is a SpotAllocationStrategy, so "nearest" can become "by floor" or "EV first" without touching ParkingLot.',
            'Taking a spot is one atomic step under a per-floor lock: two gates never get the same spot.',
            'Fees are a PricingStrategy per vehicle type; a new rule is a new class.',
            'The display board is an Observer of each floor, called outside the lock.',
            'ParkingLot gets its strategies and payment service through the constructor (dependency inversion), so tests can pass fakes.',
        ]},
        {'heading': 'Likely follow-ups', 'bullets': ['Add EV spots with a charging fee.', 'Reserve a spot in advance.', 'A lost ticket at the exit.', 'Show the cheapest floor first.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Parking lot: which classes do you start with, and why those?', 'a': 'Vehicle (with Car, Bike, Truck), Spot, ParkingFloor, Ticket, ParkingLot and Gate. Each is a noun from the requirements with its own data and job.',
         'bullets': ['VehicleType and Spot carry the size rule.', 'ParkingFloor owns which spots are free.', 'Ticket is the record that links entry to exit.', 'ParkingLot coordinates; Gate is the caller.'], 'diagram': 'classes-lot'},
        {'id': 'c02', 'q': 'Where does the rule for which spot a car gets live, and why there?', 'a': 'In a SpotAllocationStrategy that ParkingLot is given. Changing the rule (nearest, by floor, EV first) means a new class, not an edit to ParkingLot.',
         'bullets': ['That is the Strategy pattern and the open/closed principle.'], 'diagram': 'classes-strategies'},
        {'id': 'c03', 'q': 'Two gates try to take the last spot at the same moment. How do you stop a double booking?', 'a': 'Make "find a free spot and occupy it" one atomic step: poll it from the floor\'s free queue and mark it taken inside the floor\'s lock.',
         'bullets': ['Never check isFree() and occupy() as two separate calls outside a lock.', 'One lock per floor, not one for the whole lot, so gates on different floors don\'t wait for each other.', 'An alternative is compare-and-set on the spot\'s status (optimistic).'],
         'followUp': {'q': 'Why call the display board outside the lock?', 'a': 'A slow listener would hold the lock and block every gate on that floor.'}},
        {'id': 'c04', 'q': 'How is the fee worked out, and how would you add weekend pricing?', 'a': 'A PricingStrategy computes the fee from the ticket and the exit time. Weekend pricing is a new WeekendPricing class (or one that wraps HourlyPricing), picked when the lot is built.',
         'bullets': ['HourlyPricing: rate per started hour by vehicle type, first hour always charged.']},
        {'id': 'c05', 'q': 'How does the display board stay current without the floors knowing about it?', 'a': 'Observer: the board implements FloorListener and registers with each floor. A floor calls onChange with its free counts after every assign and release.', 'diagram': 'flow-park'},
        {'id': 'c06', 'q': 'Should ParkingLot be a Singleton?', 'a': 'There is one lot, so interviewers often expect it. Better: create one instance and pass it to every gate. You still get one lot, and tests can build their own.',
         'bullets': ['A static getInstance() hides the dependency and makes tests share state.', 'If you do use one, make it thread-safe (holder class or enum).']},
        {'id': 'c07', 'q': 'Why is Vehicle abstract, and who creates Car, Bike and Truck?', 'a': 'Each subclass only states its type; the size rule lives in VehicleType. A VehicleFactory turns what the gate reads (type and plate) into the right object.',
         'bullets': ['Adding a new vehicle is a new enum value and a subclass; nothing else changes.'], 'diagram': 'classes-vehicles'},
        {'id': 'c08', 'q': 'What stops two exit gates from freeing the same spot twice?', 'a': 'Exit removes the ticket from a ConcurrentHashMap and frees the spot only if remove() returned it. remove() succeeds once.'},
        {'id': 'c09', 'q': 'How would you add EV charging spots?', 'a': 'A new spot size (or an EV flag) plus an allocation strategy that tries EV spots first for electric cars, and a pricing rule that adds the charge.',
         'bullets': ['Existing classes barely change: that is what the strategies are for.']},
    ],
    'diagrams': [
        {'id': 'classes-lot', 'title': 'The lot, floors, spots and tickets', 'visual': {'input': 'Parking lot classes', 'steps': [{'caption': 'ParkingLot has floors and the active tickets; each floor has spots. Gates call the lot.', 'panels': [lot]}]}},
        {'id': 'classes-vehicles', 'title': 'Vehicles', 'visual': {'input': 'Vehicle classes', 'steps': [{'caption': 'Car, Bike and Truck are Vehicles. VehicleFactory builds the right one from a type and a plate.', 'panels': [vehicles]}]}},
        {'id': 'classes-strategies', 'title': 'What can be swapped', 'visual': {'input': 'Interfaces and their implementations', 'steps': [{'caption': 'Every rule likely to change sits behind an interface: spot choice, pricing, the display, payment.', 'panels': [strategies]}]}},
        {'id': 'flow-park', 'title': 'Park a car', 'visual': {'input': 'A car at the North gate', 'steps': steps(park_flow, [
            'Parking a car: the gate asks the lot, the lot asks its strategy, the floor hands out the spot.',
            '1 · The gate calls park(car, now) on the shared ParkingLot.',
            '2 · The lot asks its SpotAllocationStrategy for a spot.',
            '3 · Nearest-first: the strategy tries each floor in order with assign(car).',
            '4 · Under the floor\'s lock: take a spot of the right size and occupy it. Two gates can\'t get the same one.',
            '5 · After the lock, the floor tells the display board its new free counts (Observer).',
            '6 · The strategy returns the spot to the lot.',
            '7 · The lot creates a Ticket (vehicle, spot, entry time) and keeps it as active.',
            '8 · The gate gets the ticket.',
        ])}},
        {'id': 'flow-exit', 'title': 'Exit and pay', 'visual': {'input': 'The car leaves after 2 h 10 min', 'steps': steps(exit_flow, [
            'Leaving: price the stay, take payment, then free the spot exactly once.',
            '1 · The gate calls exit(ticketId, now).',
            '2 · The lot asks its PricingStrategy for the fee.',
            '3 · Hourly: 3 started hours × Rs 50 = Rs 150.',
            '4 · The lot asks the PaymentService to take it. If payment fails, the car stays.',
            '5 · The ticket is removed from the active map. remove() succeeds once, so a second gate can\'t free the spot again.',
            '6 · The floor takes the spot back under its lock.',
            '7 · The board hears about the free spot.',
            '8 · The gate gets the fee to show.',
        ])}},
    ],
    'code': {'language': 'Java', 'run': RUN, 'files': files},
})

# ---------------------------------------------------------------- Patterns and principles
uses('parking-lot', {'locks': 'One lock per floor makes finding and taking a spot one atomic step.'})

pattern('strategy', 'Strategy', 'Put each version of a rule behind one interface and pick one at runtime.',
        [{'heading': 'What it is', 'body': ['A family of interchangeable algorithms behind one interface. The class that uses them holds the interface and never asks which one it has.']},
         {'heading': 'Reach for it when', 'bullets': ['A rule has several versions (pricing, spot choice, discounts, routing).', 'You hear "and later we may add…" about a rule.', 'You are about to write a switch on a type to pick behaviour.']},
         {'heading': 'Look-alikes', 'bullets': ['State: the object swaps its own behaviour as it changes state; Strategy is picked from outside.', 'Factory: decides which object to create; Strategy is about the behaviour once you have it.', 'Template method: varies steps through inheritance; Strategy through composition.']}],
        [{'id': 'c01', 'q': 'Strategy: what problem does it solve, in one sentence?', 'a': 'It lets a rule vary without editing the class that uses it: each version is its own class behind one interface.'},
         {'id': 'c02', 'q': 'Strategy vs State: how do you tell them apart?', 'a': 'Strategy is chosen by the caller and usually stays put. State objects replace each other as the object moves through its states (a vending machine going from Idle to HasMoney).'},
         {'id': 'c03', 'q': 'What smell in code tells you a Strategy is missing?', 'a': 'A switch or if-chain on a type that decides behaviour, repeated wherever the behaviour is needed.'}],
        ('PricingStrategy.java', '''
interface PricingStrategy {
    long fee(Ticket t, Instant exit);
}

class HourlyPricing implements PricingStrategy {
    public long fee(Ticket t, Instant exit) { /* rate × started hours */ }
}

class ParkingLot {
    private final PricingStrategy pricing;   // given, never switched on
    ParkingLot(PricingStrategy pricing) { this.pricing = pricing; }
}'''),
        'Spot choice (SpotAllocationStrategy) and fees (PricingStrategy).')

pattern('observer', 'Observer', 'Let many objects hear about a change without the source knowing who they are.',
        [{'heading': 'What it is', 'body': ['A subject keeps a list of listeners and calls them when something changes. Listeners register themselves; the subject only knows the interface.']},
         {'heading': 'Reach for it when', 'bullets': ['Several parts react to one event (a display, a log, notifications).', 'You want to add a new reaction without touching the source.']},
         {'heading': 'Traps', 'bullets': ['Calling listeners while holding a lock: a slow one blocks everyone.', 'Listeners never removed: memory leaks.', 'Order of listeners is not guaranteed; don\'t depend on it.']}],
        [{'id': 'c01', 'q': 'Observer: what does the subject know about its listeners?', 'a': 'Only the listener interface. It never knows their concrete classes, so adding a new listener changes nothing in the subject.'},
         {'id': 'c02', 'q': 'Why notify listeners outside a lock?', 'a': 'A listener can be slow or call back into the subject. Inside the lock that blocks every other thread, or deadlocks.'}],
        ('FloorListener.java', '''
interface FloorListener {
    void onChange(int floor, Map<SpotType, Integer> free);
}

class ParkingFloor {
    private final List<FloorListener> listeners = new CopyOnWriteArrayList<>();
    void addListener(FloorListener l) { listeners.add(l); }
    private void notifyListeners() {
        for (FloorListener l : listeners) l.onChange(number, freeCounts());
    }
}'''),
        'The display board listens to every floor.')

pattern('factory', 'Factory', 'One place that decides which concrete class to create.',
        [{'heading': 'What it is', 'body': ['A method (or class) that takes what you know (a type code, a config value) and returns the right object behind a common type. Callers never use new on the concrete classes.']},
         {'heading': 'Reach for it when', 'bullets': ['The class to build depends on input (vehicle type, payment method, file format).', 'Creating an object takes several steps you don\'t want repeated.']},
         {'heading': 'Look-alikes', 'bullets': ['Builder: one class with many optional parts, built step by step.', 'Abstract factory: families of related objects that must match.']}],
        [{'id': 'c01', 'q': 'Factory: what does it buy you over calling new directly?', 'a': 'The choice of concrete class lives in one place. Adding a type changes the factory, not every caller.'},
         {'id': 'c02', 'q': 'Factory vs Builder: when is each the right call?', 'a': 'Factory picks which class to create. Builder assembles one class with many optional fields without a giant constructor.'}],
        ('VehicleFactory.java', '''
final class VehicleFactory {
    static Vehicle create(VehicleType type, String plate) {
        return switch (type) {
            case BIKE -> new Bike(plate);
            case CAR -> new Car(plate);
            case TRUCK -> new Truck(plate);
        };
    }
}'''),
        'VehicleFactory builds Car, Bike or Truck from what the gate reads.')

pattern('singleton', 'Singleton', 'Exactly one instance, reachable from anywhere. Often expected, often overused.',
        [{'heading': 'What it is', 'body': ['A class that allows only one instance and hands it out through a static method.']},
         {'heading': 'When it is fair', 'bullets': ['There is genuinely one of something (a config registry, a logger).', 'The interviewer asks for it.']},
         {'heading': 'Traps', 'bullets': ['Hidden dependency: callers reach for it instead of being given it.', 'Tests share its state.', 'Lazy creation must be thread-safe: use a holder class or an enum, not an unsynchronised null check.']}],
        [{'id': 'c01', 'q': 'Singleton: what is the thread-safe way to write one in Java?', 'a': 'An enum with one value, or a static holder class: the JVM creates it once, lazily and safely.'},
         {'id': 'c02', 'q': 'Why do many designers avoid Singleton, and what do they do instead?', 'a': 'It is a global that hides dependencies and makes tests share state. Instead they create one instance at startup and pass it in.'}],
        ('Registry.java', '''
// Holder idiom: created on first use, thread-safe without locks.
final class Registry {
    private Registry() {}
    private static final class Holder {
        static final Registry INSTANCE = new Registry();
    }
    static Registry get() { return Holder.INSTANCE; }
}'''),
        'Often expected for ParkingLot; here one instance is passed to every gate instead.')

pattern('srp', 'Single responsibility (S)', 'A class should have one reason to change.',
        [{'heading': 'In one line', 'body': ['Each class does one job, so a change to one requirement touches one class.']},
         {'heading': 'Spot a violation', 'bullets': ['A class that saves to the database and also sends email.', 'A name with "And" or "Manager" doing everything.', 'Changes for unrelated reasons keep landing in the same file.']}],
        [{'id': 'c01', 'q': 'Single responsibility: what does "one reason to change" mean in practice?', 'a': 'One requirement owner. If pricing rules and receipt formatting both change the same class, it has two responsibilities.'},
         {'id': 'c02', 'q': 'Give an example of breaking SRP and the fix.', 'a': 'An Invoice that calculates totals, prints itself and saves to the database. Split into Invoice (totals), InvoicePrinter and InvoiceRepository.'}],
        used_note='ParkingFloor only hands out spots; pricing and payment live elsewhere.')

pattern('ocp', 'Open/closed (O)', 'Open for extension, closed for modification.',
        [{'heading': 'In one line', 'body': ['Add behaviour by adding code (a new class), not by editing working code.']},
         {'heading': 'Spot a violation', 'bullets': ['A switch on a type that grows every time a type is added.', 'Editing a tested class to support a new case.']},
         {'heading': 'Usual fix', 'bullets': ['An interface plus one class per case (Strategy, polymorphism).']}],
        [{'id': 'c01', 'q': 'Open/closed: how do you add a new discount type without editing checkout?', 'a': 'Checkout depends on a Discount interface. A new discount is a new class implementing it; checkout\'s code stays as it is.'},
         {'id': 'c02', 'q': 'What is the classic code smell that breaks open/closed?', 'a': 'A switch or if-chain on a type code that must be edited for every new type.'}],
        used_note='New pricing or allocation rules are new classes, not edits.')

pattern('lsp', 'Liskov substitution (L)', 'A subclass must work anywhere its parent does.',
        [{'heading': 'In one line', 'body': ['If code works with the parent, it must keep working when handed any subclass: no surprise exceptions, no tighter rules.']},
         {'heading': 'Spot a violation', 'bullets': ['A subclass that throws UnsupportedOperationException for an inherited method.', 'Square extends Rectangle, where setting the width also changes the height.', 'Callers checking instanceof before calling.']}],
        [{'id': 'c01', 'q': 'Liskov substitution: why is Square extends Rectangle the classic violation?', 'a': 'Code that sets width and height separately expects area = w × h. A Square changes both sides together, so that code breaks when given a Square.'},
         {'id': 'c02', 'q': 'A Penguin extends Bird and its fly() throws. What is wrong and how do you fix it?', 'a': 'Callers of Bird.fly() break with a Penguin. Move fly() to a FlyingBird type that only flying birds extend.'}],
        used_note='Car, Bike and Truck can stand in for Vehicle anywhere.')

pattern('isp', 'Interface segregation (I)', 'Many small interfaces beat one big one.',
        [{'heading': 'In one line', 'body': ['No class should be forced to implement methods it does not use.']},
         {'heading': 'Spot a violation', 'bullets': ['Implementations full of empty methods or throw new UnsupportedOperationException().', 'One Machine interface with print, scan and fax for a printer that only prints.']}],
        [{'id': 'c01', 'q': 'Interface segregation: what does a violation look like in code?', 'a': 'A class implements an interface but leaves several methods empty or throwing, because it only needs some of them.'},
         {'id': 'c02', 'q': 'How do you fix a fat interface?', 'a': 'Split it by what callers actually use (Printer, Scanner), and let a class implement the ones it supports.'}])

pattern('dip', 'Dependency inversion (D)', 'Depend on interfaces, and have them passed in.',
        [{'heading': 'In one line', 'body': ['High-level code depends on abstractions, not on concrete classes; the concrete ones are passed in (usually through the constructor).']},
         {'heading': 'Spot a violation', 'bullets': ['A service that does new MySqlRepository() inside itself.', 'Can\'t test a class without a real database or network.']}],
        [{'id': 'c01', 'q': 'Dependency inversion: what changes in the code when you apply it?', 'a': 'The class takes an interface in its constructor instead of creating a concrete class itself. Production passes the real one; tests pass a fake.'},
         {'id': 'c02', 'q': 'Dependency inversion vs dependency injection?', 'a': 'Inversion is the principle (depend on abstractions). Injection is the technique (pass them in from outside).'}],
        used_note='ParkingLot is given its strategies and PaymentService through the constructor.')

import patterns_more  # noqa: E402,F401

# ---------------------------------------------------------------- Drill
Q = []


def q(id, type, prompt, answer, distractors, why, code=None):
    Q.append({'id': id, 'type': type, 'prompt': prompt, 'answer': answer, 'options': [answer, *distractors], 'why': why, **({'code': code.strip('\n')} if code else {})})


q('p01', 'pattern', 'Restaurants switch between flat, percentage and buy-one-get-one discounts. Checkout must not change when a new discount type is added.', 'strategy', ['decorator', 'observer', 'singleton'],
  'Each discount is an interchangeable rule behind one Discount interface; checkout only calls apply(). A Factory might pick which one, but swapping the rule itself is Strategy.')
q('p02', 'pattern', 'When a seat is booked, the app must send an SMS, update the seat map on every open screen and write an audit log. More reactions will be added later.', 'observer', ['strategy', 'command', 'factory'],
  'One event, many independent reactions that register themselves: Observer. The booking code never needs to know who is listening.')
q('p03', 'pattern', 'An app reads a payment method from a request (card, UPI, wallet) and needs the right payment handler, built in one place.', 'factory', ['strategy', 'adapter', 'singleton'],
  'Choosing which concrete class to create from an input is a Factory. The handlers themselves may well be strategies, but the question is how you create them.')
q('p04', 'pattern', 'Ride sharing must support "nearest driver", "highest rated" and "cheapest" matching, chosen per city.', 'strategy', ['observer', 'state', 'builder'],
  'Several versions of one rule, picked from outside: Strategy. State would be the ride itself moving from requested to on-trip.')
q('p05', 'pattern', 'Every part of the app must read settings from the same in-memory registry, loaded once at startup.', 'singleton', ['factory', 'observer', 'facade'],
  'One shared instance is the Singleton intent. In an interview, mention you could also create it once and pass it in.')
q('p06', 'pattern', 'A stock app must update the price chart, the portfolio total and alert rules whenever a new price arrives.', 'observer', ['strategy', 'chain-of-responsibility', 'proxy'],
  'Many listeners react to one stream of changes: Observer.')
q('p07', 'pattern', 'A logger must write to the console, a file or a remote server depending on config, and the code that logs must not care which.', 'strategy', ['singleton', 'observer', 'template-method'],
  'The sink is a swappable rule behind one interface (LogWriter). The logger may be a Singleton, but where it writes is Strategy.')
q('p08', 'pattern', 'A notification system builds Email, SMS or Push senders from a channel name in each message.', 'factory', ['observer', 'decorator', 'command'],
  'Turning a channel name into the right sender object is a Factory.')
q('s01', 'principle', 'What does this class break?', 'srp', ['ocp', 'isp', 'dip'],
  'It calculates, formats a receipt and sends email: three reasons to change. Split it into Billing, ReceiptPrinter and Mailer.',
  '''
class OrderService {
    long total(Order o) { /* sum lines, tax */ }
    String receipt(Order o) { /* format text */ }
    void emailReceipt(Order o) { /* SMTP */ }
}''')
q('s02', 'principle', 'Every new shape means editing this method. What does it break?', 'ocp', ['srp', 'lsp', 'isp'],
  'Adding behaviour should mean adding a class (Shape.area()), not editing a switch that grows forever.',
  '''
double area(Shape s) {
    switch (s.type) {
        case CIRCLE: return Math.PI * s.r * s.r;
        case SQUARE: return s.side * s.side;
        // add a case for every new shape...
    }
}''')
q('s03', 'principle', 'What does this subclass break?', 'lsp', ['isp', 'ocp', 'srp'],
  'Code that works with any Bird breaks when handed an Ostrich. Only flying birds should have fly().',
  '''
class Bird { void fly() { /* ... */ } }

class Ostrich extends Bird {
    @Override
    void fly() { throw new UnsupportedOperationException(); }
}''')
q('s04', 'principle', 'A basic printer is forced to implement this. What does it break?', 'isp', ['lsp', 'srp', 'dip'],
  'One fat interface forces empty or throwing methods. Split it into Printer, Scanner and Fax.',
  '''
interface Machine {
    void print(Doc d);
    void scan(Doc d);
    void fax(Doc d);
}

class BasicPrinter implements Machine {
    public void print(Doc d) { /* ... */ }
    public void scan(Doc d) { }   // can't
    public void fax(Doc d) { }    // can't
}''')
q('s05', 'principle', 'You can\'t test this without a real database. What does it break?', 'dip', ['srp', 'ocp', 'isp'],
  'The service creates its concrete dependency itself. Take a UserRepository interface in the constructor instead.',
  '''
class UserService {
    private final MySqlUserRepository repo = new MySqlUserRepository();

    User find(String id) { return repo.byId(id); }
}''')
q('s06', 'principle', 'What does this break?', 'ocp', ['srp', 'dip', 'lsp'],
  'Each new payment type means editing pay(). Put each behind a PaymentMethod interface and add classes instead.',
  '''
void pay(String method, long amount) {
    if (method.equals("CARD")) { /* ... */ }
    else if (method.equals("UPI")) { /* ... */ }
    else if (method.equals("WALLET")) { /* ... */ }
}''')
q('s07', 'principle', 'This class reads a file, parses CSV, validates rows and writes to the database. What does it break?', 'srp', ['dip', 'isp', 'lsp'],
  'Four jobs, four reasons to change. Split into a reader, a parser, a validator and a repository.',
  '''
class Importer {
    void run(Path file) {
        // read the file, parse CSV, validate each row,
        // then INSERT into the database
    }
}''')
q('s08', 'principle', 'A report service builds its own email sender. What does it break?', 'dip', ['ocp', 'srp', 'isp'],
  'High-level code depends on a concrete class it creates. Depend on a Notifier interface and have it passed in.',
  '''
class ReportService {
    void send(Report r) {
        new SmtpEmailSender("smtp.corp").send(r.toEmail());
    }
}''')

q('p09', 'pattern', 'A ticket machine acts differently when idle, when money is in and while printing. Every method switches on a status field.', 'state', ['strategy', 'command', 'observer'],
  'Behaviour depends on the machine\'s own status and changes as it moves on: State. Each status becomes a class that handles every action.')
q('p10', 'pattern', 'A coffee app prices drinks with any mix of extra shot, oat milk and syrup, and new add-ons keep arriving.', 'decorator', ['builder', 'factory', 'strategy'],
  'Each add-on wraps the drink and adds its price, and wrappers stack in any combination: Decorator.')
q('p11', 'pattern', 'A text editor needs undo and redo for typing, deleting and formatting.', 'command', ['observer', 'state', 'strategy'],
  'Each edit becomes an object that can execute and undo itself, kept on a stack: Command.')
q('p12', 'pattern', 'Every API request passes authentication, then rate limiting, then validation. Any step can reject it, and steps are added often.', 'chain-of-responsibility', ['decorator', 'observer', 'facade'],
  'A request travels along handlers that each pass it on or stop it: Chain of responsibility.')
q('p13', 'pattern', 'CSV and PDF exports share the same steps (fetch, filter, format, save) in a fixed order. Only the formatting differs.', 'template-method', ['strategy', 'builder', 'adapter'],
  'A fixed skeleton with one step filled in by subclasses: Template method. Strategy would fit if the whole export had to be swapped at runtime.')
q('p14', 'pattern', 'Your code calls PaymentGateway.charge(amount). The vendor SDK you must use only has makePayment(Money, Card).', 'adapter', ['facade', 'proxy', 'decorator'],
  'Wrap the SDK in a class that implements PaymentGateway and translates the call: Adapter.')
q('p15', 'pattern', 'Placing an order calls inventory, payment, shipping and email in a set order, and every caller repeats that sequence.', 'facade', ['adapter', 'chain-of-responsibility', 'command'],
  'One simple entry point (placeOrder) in front of several classes: Facade.')
q('p16', 'pattern', 'A large image should load from disk only when it is first shown, behind the same Image interface.', 'proxy', ['decorator', 'singleton', 'factory'],
  'A stand-in with the same interface that creates the real object on first use: a virtual Proxy.')
q('p17', 'pattern', 'An HttpRequest has a URL plus a dozen optional headers, timeouts and retry settings, and the constructors keep growing.', 'builder', ['factory', 'decorator', 'facade'],
  'Many optional parts assembled step by step and checked once in build(): Builder.')
q('s09', 'principle', 'Tax is worked out like this in both Cart and Invoice. What does it break?', 'dry', ['srp', 'kiss', 'ocp'],
  'The same rule (18% tax) lives in two places and will drift apart. Give it one home, such as a TaxCalculator.',
  """
// Cart.java
long total() { return subtotal + subtotal * 18 / 100; }

// Invoice.java
long total() { return amount + amount * 18 / 100; }""")
q('s10', 'principle', 'This is how the app adds two numbers. What does it ignore?', 'kiss', ['dry', 'lsp', 'isp'],
  'Several layers for a one-line job. Keep it simple until a real need appears.',
  """
Calculator c = new CalculatorFactoryProvider()
    .getFactory("default")
    .create(new CalculatorConfig.Builder().build());
int sum = c.execute(new AddOperation(2, 3)).getValue();""")
q('s11', 'principle', 'Splitwise only needs rupees, but someone added a CurrencyConverter, an exchange-rate cache and a plugin loader "for later". What does this ignore?', 'yagni', ['ocp', 'dry', 'srp'],
  'Features nobody asked for, built ahead of time, which must now be maintained: YAGNI.')
q('s12', 'principle', 'What does this line break?', 'law-of-demeter', ['srp', 'isp', 'dip'],
  'The caller reaches through the order into the customer\'s wallet. Tell the nearest object to do it: order.pay(), and Order calls customer.pay(total()) itself.',
  """
order.getCustomer().getWallet().debit(order.getTotal());""")
q('s13', 'principle', 'Shapes come in colours, and the classes keep multiplying. What would fix this?', 'composition-over-inheritance', ['lsp', 'ocp', 'dry'],
  'A subclass for every shape and colour pair explodes. Let a Shape hold a Color instead.',
  """
class RedCircle extends Circle { }
class BlueCircle extends Circle { }
class RedSquare extends Square { }
class BlueSquare extends Square { }
// ...one class per shape and colour""")

with open(os.path.join(ROOT, 'content/lld/drill.json'), 'w') as f:
    json.dump({'questions': Q}, f, indent=1, ensure_ascii=False)
    f.write('\n')
print('written', len(os.listdir(OUT)), 'chapters,', len(Q), 'drill questions')
