"""Chapter 22: Design a Hotel Reservation System (design chapter). Volume 2."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
HOTELS = 5_000
ROOMS = 1_000_000
OCCUPANCY = 0.7
STAY = 3
bookings_day = ROOMS * OCCUPANCY / STAY
book_qps = bookings_day / 86_400
VIEW_RATIO = 100            # detail views per booking (funnel: browse → details → book)
view_qps = book_qps * VIEW_RATIO
inv_rows = HOTELS * 20 * 365 * 2     # hotel × room type × date, two years ahead

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: making a reservation
N1 = [node('app', 'Guest', L, 40, 'client'), node('gw', 'API gateway', R, 40),
      node('res', 'Reservation service', R, 150, w=136), node('db', 'Reservation DB', L, 150, 'db', w=124),
      node('pay', 'Payment service', R, 260, w=124)]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'app', 'app', note='reservation_id'), H(2, 'app', 'gw'), H(3, 'gw', 'res'), H(4, 'res', 'db'), H(5, 'res', 'pay'), H(6, 'res', 'db'),
    H(7, 'gw', 'app', reply=True),
], 'book a room',
    'A guest books a King room at Hotel 211 for 3–5 June. Inventory is counted per hotel, room type and night; a specific room is assigned at check-in.',
    ['When the booking page opens, the app gets a reservation_id (an idempotency key). Pressing "Book" twice sends the same ID.',
     'POST /reservations {reservation_id, hotel 211, King, 3–5 June}.',
     'The gateway forwards it to the reservation service.',
     'In one transaction: check every night has a room left (reserved < total × 1.1 if overbooking is allowed), increment reserved for each night, and insert the reservation with the reservation_id as its unique key.',
     'Charge the guest. If payment fails, the reservation is cancelled and the nights released.',
     'Mark the reservation PAID.',
     'The guest gets the confirmation. A retry with the same reservation_id hits the unique key and returns this same booking.'],
    extras={4: ([mp('room_type_inventory (hotel 211, King)', [('3 June', 'reserved 99 → 100 / total 100'), ('4 June', 'reserved 87 → 88 / total 100')], {'3 June': 'compare'})], {})})
d_book = diagram('book', 'Making a reservation', 'Hotel 211, King, 3–5 June', S1)

# ---------------------------------------------------------------- diagram 2: double booking
S2 = Steps()
S2.add('The last King room for 3 June. Two guests press Book at the same moment.', mp('3 June, King', [('total', 100), ('reserved', 99), ('version', 7)]))
S2.add('Both read "reserved 99 < 100", so both think a room is free. Without protection, both would write 100 and the hotel is double-booked.',
       mp('reads', [('guest A', 'reserved 99, version 7'), ('guest B', 'reserved 99, version 7')], {'guest A': 'compare', 'guest B': 'compare'}))
S2.add('Optimistic locking: UPDATE … SET reserved = 100, version = 8 WHERE version = 7. A\'s update matches and wins.',
       mp('3 June, King', [('reserved', 100), ('version', 8)], {'reserved': 'good'}), text('guest A', '1 row updated ✓'))
S2.add('B\'s update finds version 8, not 7: 0 rows updated. B re-reads, sees no rooms, and is told it is sold out. (A CHECK constraint reserved ≤ total gives the same safety.)',
       text('guest B', '0 rows updated → sold out'))
d_double = diagram('double-booking', 'Stopping double booking', 'last room, two guests', S2)

chapter = {
    'slug': 'hotel-reservation', 'title': 'Design a Hotel Reservation System', 'kind': 'design',
    'blurb': 'Inventory per hotel, room type and night; idempotent bookings; and no double booking under concurrency.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Guests view hotels and book a room type for a date range; hotels manage rooms and prices. Allow about 10% overbooking. The system must never sell more than that, and never charge twice.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{HOTELS:,} hotels, {ROOMS / 1e6:.0f}M rooms, {int(OCCUPANCY * 100)}% full, {STAY}-night stays ≈ {bookings_day:,.0f} bookings a day ≈ {book_qps:.0f}/s.',
                     f'Views outnumber bookings ~{VIEW_RATIO}:1 ≈ {view_qps:,.0f} views/s: reads matter more than writes.',
                     f'Inventory rows: hotel × room type × night for 2 years ≈ {inv_rows / 1e6:.0f}M; fits one database.']},
        {'heading': 'The core design',
         'bullets': ['Services: hotel, rate (prices per date), reservation, payment, plus an API gateway.',
                     'room_type_inventory(hotel_id, room_type_id, date, total, reserved): book a type, assign a room at check-in.',
                     'A relational database: bookings need transactions and constraints.']},
        {'heading': 'Key decisions',
         'bullets': ['Idempotency: the client sends a reservation_id that is the reservation\'s unique key, so double clicks and retries can\'t book twice.',
                     'Concurrency: optimistic locking (version) or a constraint reserved ≤ total; pessimistic locks are simpler but slower.',
                     'Cache inventory in Redis for searches, with the database as the source of truth.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Shard by hotel_id when traffic grows.', 'Keeping data consistent across services: a saga with compensating steps (refund, release).',
                     'Reservation states: pending, paid, refunded, cancelled.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Hotel reservation: why store inventory per room type and night rather than per room?',
         'a': 'Guests book a type (King) for a date range; the exact room is assigned at check-in. A row per (hotel, room type, date) with total and reserved makes "is there a room?" one range read.', 'diagram': 'book'},
        {'id': 'c02', 'q': 'How do you stop a guest being booked twice when they double-click or the network retries?',
         'a': 'Idempotency: the app gets a reservation_id when the page opens and sends it with the request. It is the reservation\'s unique key, so a repeat is rejected and the existing booking is returned.', 'diagram': 'book'},
        {'id': 'c03', 'q': 'Two guests book the last room at the same moment. How do you prevent double booking?',
         'a': 'Make the check and the increment atomic: optimistic locking (update only if the version is unchanged), a constraint reserved ≤ total, or a pessimistic row lock.', 'diagram': 'double-booking'},
        {'id': 'c04', 'q': 'Optimistic vs pessimistic locking for hotel inventory?',
         'a': 'Optimistic is fast and holds no locks; it suits a hotel system, where contention per room type and night is low. Pessimistic (SELECT … FOR UPDATE) is simple but makes others wait, and can deadlock.'},
        {'id': 'c05', 'q': 'How do you support 10% overbooking?',
         'a': 'Allow a booking while reserved < total × 1.1, checked in the same atomic update.'},
        {'id': 'c06', 'q': 'Where does a cache help, and what is the risk?',
         'a': 'Cache inventory in Redis for the many availability reads. The cache can be briefly stale, so the final check at booking time must hit the database.'},
        {'id': 'c07', 'q': 'Reservation and payment live in different services. How do you keep them consistent?',
         'a': 'A saga: reserve, then charge; if a step fails, run compensating steps (cancel the reservation, release the nights, refund). Two-phase commit across services is usually avoided.'},
    ],
    'design': {
        'prompt': 'Design a hotel reservation system for a hotel chain (like Marriott).',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What can guests and hotels do?',
             'bullets': ['View hotels and rooms; book and cancel; hotels manage rooms and rates; ~10% overbooking.',
                         f'≈ {book_qps:.0f} bookings/s, ≈ {view_qps:,.0f} views/s.']},
            {'title': 'API and data model', 'prompt': 'Which endpoints and tables?',
             'bullets': ['POST /reservations {reservation_id, hotel, room type, dates}; GET/DELETE /reservations/{id}.',
                         'hotel, room_type, rate(hotel, type, date, price), room_type_inventory(hotel, type, date, total, reserved), reservation(id PK, …, status).']},
            {'title': 'High-level design', 'prompt': 'Which services?',
             'bullets': ['API gateway → hotel, rate, reservation, payment services; relational DB; Redis cache for inventory.'], 'diagram': 'book'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Idempotent booking.', 'Double booking: optimistic vs pessimistic locks, constraints.', 'Cache consistency.', 'Sagas across services; sharding by hotel.'],
             'diagram': 'double-booking'},
        ],
    },
    'diagrams': [d_book, d_double],
}

write_catalog()
save_chapter(chapter)
