"""Chapter: Consistent Hashing (concept chapter: recap, concept cards, diagrams; no design card)."""
from sdlib import Steps, diagram, ring, mp, text, save_chapter, write_catalog

COLORS = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}


def owner(pos, servers):
    """First server at or after pos going clockwise (wraps past 359 to the smallest position)."""
    ordered = sorted(servers.items(), key=lambda kv: kv[1])
    for name, p in ordered:
        if p >= pos:
            return name
    return ordered[0][0]


def ring_points(servers, keys, owners=None):
    pts = [{'id': s, 'label': s, 'pos': p, 'type': 'server', 'color': COLORS[s[0]]} for s, p in servers.items()]
    for k, p in keys.items():
        pt = {'id': k, 'label': k, 'pos': p, 'type': 'key'}
        if owners and k in owners:
            pt['color'] = COLORS[owners[k][0]]
        pts.append(pt)
    return pts


def prev_pos(pos, servers):
    """Position of the server just counter-clockwise of pos."""
    before = [p for p in servers.values() if p < pos]
    return max(before) if before else max(servers.values())


# ---------------------------------------------------------------- diagram 1: why hash % N breaks
hashes = {'k0': 18, 'k1': 33, 'k2': 47, 'k3': 60, 'k4': 72, 'k5': 85, 'k6': 91, 'k7': 104}
S1 = Steps()
four = {k: h % 4 for k, h in hashes.items()}
S1.add('Eight keys, four cache servers (0–3). Each key goes to server hash % 4.',
       mp('key → hash → server', [(k, f'{h} → s{four[k]}') for k, h in hashes.items()]), servers=4)
five = {k: h % 5 for k, h in hashes.items()}
moved = [k for k in hashes if four[k] != five[k]]
S1.add('Traffic grows, so we add a fifth server. Now every key is placed with hash % 5.',
       mp('key → hash → server', [(k, f'{h} → s{five[k]}') for k, h in hashes.items()], {k: 'active' for k in hashes}), servers=5)
S1.add(f'{len(moved)} of {len(hashes)} keys now live on a different server. For a cache, every one of them is a miss and a trip to the database.',
       mp('key → before → after', [(k, f's{four[k]} → s{five[k]}') for k in hashes], {k: ('bad' if k in moved else 'good') for k in hashes}),
       moved=f'{len(moved)}/{len(hashes)}')
S1.add('With N servers, changing N to N + 1 moves about N/(N + 1) of all keys. The more servers you have, the worse a resize gets.',
       mp('key → before → after', [(k, f's{four[k]} → s{five[k]}') for k in hashes], {k: ('bad' if k in moved else 'good') for k in hashes}),
       moved=f'{len(moved)}/{len(hashes)}')
d_modn = diagram('mod-n', 'Why hash % N breaks', '8 keys, 4 → 5 servers', S1)
MODN_MOVED = (len(moved), len(hashes))

# ---------------------------------------------------------------- diagram 2: the ring and lookups
servers = {'A': 20, 'B': 110, 'C': 200, 'D': 290}
keys = {'k0': 50, 'k1': 95, 'k2': 150, 'k3': 230, 'k4': 260, 'k5': 330}
owners = {k: owner(p, servers) for k, p in keys.items()}
S2 = Steps()
S2.add('Take the whole output range of the hash function and bend it into a circle: the largest value sits right next to 0.',
       ring([], label='hash ring'))
S2.add('Hash each server (by name or IP) and place it on the ring.',
       ring(ring_points(servers, {}), label='hash ring'))
S2.add('Hash each key with the same function and place it on the same ring.',
       ring(ring_points(servers, keys), label='hash ring'))
for k in ['k0', 'k3', 'k5']:
    o = owners[k]
    wrap = ' It wraps past the top of the ring.' if servers[o] < keys[k] else ''
    S2.add(f'Lookup {k}: walk clockwise from its position until the first server. That is {o}.{wrap}',
           ring(ring_points(servers, keys, {k: o}), arcs=[{'from': keys[k], 'to': servers[o], 'mark': 'active'}],
                marks={k: 'active', o: 'active'}, label='hash ring'), key=k, server=o)
S2.add('Every key belongs to the next server clockwise. Each server owns the arc between its predecessor and itself.',
       ring(ring_points(servers, keys, owners), label='hash ring'),
       mp('server → keys', [(s, ', '.join(k for k in keys if owners[k] == s) or '–') for s in servers]))
d_ring = diagram('ring', 'Placing servers and keys, clockwise lookup', '4 servers, 6 keys', S2)

# ---------------------------------------------------------------- diagram 3: add and remove a server
S3 = Steps()
S3.add('Starting point: four servers, six keys, each key on the next server clockwise.',
       ring(ring_points(servers, keys, owners), label='hash ring'))
plus = {**servers, 'E': 250}
own_plus = {k: owner(p, plus) for k, p in keys.items()}
moved_add = [k for k in keys if own_plus[k] != owners[k]]
lo = prev_pos(250, plus)
S3.add(f'Add server E at position 250. Only keys between its counter-clockwise neighbour (C at {lo}) and E can be affected.',
       ring(ring_points(plus, keys, owners), arcs=[{'from': lo, 'to': 250, 'mark': 'window'}], marks={'E': 'active'}, label='hash ring'))
S3.add(f'{", ".join(moved_add)} moves from {owners[moved_add[0]]} to E. The other {len(keys) - len(moved_add)} keys stay where they were.',
       ring(ring_points(plus, keys, own_plus), arcs=[{'from': lo, 'to': 250, 'mark': 'window'}], marks={k: 'bad' for k in moved_add} | {'E': 'active'}, label='hash ring'),
       moved=f'{len(moved_add)}/{len(keys)}')
minus = {s: p for s, p in plus.items() if s != 'B'}
own_minus = {k: owner(p, minus) for k, p in keys.items()}
moved_rm = [k for k in keys if own_minus[k] != own_plus[k]]
S3.add('Now server B fails. Its keys have to go somewhere.',
       ring(ring_points(plus, keys, own_plus), marks={'B': 'bad'} | {k: 'compare' for k in moved_rm}, label='hash ring'))
S3.add(f'B\'s keys ({", ".join(moved_rm)}) slide clockwise to the next server, {own_minus[moved_rm[0]]}. Nothing else moves.',
       ring(ring_points(minus, keys, own_minus), marks={k: 'bad' for k in moved_rm}, label='hash ring'),
       moved=f'{len(moved_rm)}/{len(keys)}')
S3.add('On average only k / n keys move when a server joins or leaves (k keys, n servers), compared with almost all of them under hash % N.',
       ring(ring_points(minus, keys, own_minus), label='hash ring'))
d_change = diagram('add-remove', 'Adding and removing a server', 'add E, then remove B', S3)

# ---------------------------------------------------------------- diagram 4: uneven load and virtual nodes
keys12 = {f'k{i}': p for i, p in enumerate([25, 60, 75, 100, 140, 160, 185, 230, 265, 300, 340, 350])}


def loads(srv, ks):
    counts = {}
    for p in ks.values():
        o = owner(p, srv)[0]
        counts[o] = counts.get(o, 0) + 1
    return counts


S4 = Steps()
clumped = {'A': 10, 'B': 40, 'C': 70}
own_c = {k: owner(p, clumped) for k, p in keys12.items()}
L = loads(clumped, keys12)
S4.add('Hash positions are random, so servers can land close together. Here A, B and C all sit in one corner of the ring.',
       ring(ring_points(clumped, keys12, own_c), label='one point per server'),
       mp('keys per server', [(s, L.get(s, 0)) for s in 'ABC'], {'A': 'bad'}))
S4.add(f'A owns the huge arc from 70 all the way round to 10, so it gets {L["A"]} of the 12 keys while B gets {L.get("B", 0)} and C gets {L.get("C", 0)}.',
       ring(ring_points(clumped, keys12, own_c), arcs=[{'from': 70, 'to': 10, 'mark': 'bad'}], marks={'A': 'bad'}, label='one point per server'),
       mp('keys per server', [(s, L.get(s, 0)) for s in 'ABC'], {'A': 'bad'}))
vn = {'A1': 10, 'C1': 50, 'C2': 90, 'A2': 130, 'B1': 170, 'B2': 210, 'A3': 250, 'B3': 290, 'C3': 330}
own_v = {k: owner(p, vn) for k, p in keys12.items()}
LV = loads(vn, keys12)
S4.add('Virtual nodes: give each server several positions on the ring (A1, A2, A3 …). Each position is a separate hash, e.g. of "A#1", "A#2".',
       ring(ring_points(vn, {}), label='three virtual nodes per server'))
S4.add(f'Each server now owns several small arcs instead of one random-sized one. Load evens out: A {LV["A"]}, B {LV["B"]}, C {LV["C"]}.',
       ring(ring_points(vn, keys12, own_v), label='three virtual nodes per server'),
       mp('keys per server', [(s, LV[s]) for s in 'ABC'], {s: 'good' for s in 'ABC'}))
vn2 = {s: p for s, p in vn.items() if s[0] != 'B'}
own_v2 = {k: owner(p, vn2) for k, p in keys12.items()}
gone = [k for k in keys12 if own_v[k][0] == 'B']
to = sorted({own_v2[k][0] for k in gone})
LV2 = loads(vn2, keys12)
S4.add(f'And if B fails, its keys are spread over {" and ".join(to)} instead of all landing on one unlucky neighbour.',
       ring(ring_points(vn2, keys12, own_v2), marks={k: 'compare' for k in gone}, label='B removed'),
       mp('keys per server', [(s, LV2.get(s, 0)) for s in 'AC']))
S4.add('Real systems use far more points per server, from dozens to hundreds (older Cassandra versions defaulted to 256), which keeps every server close to the average.',
       ring(ring_points(vn, keys12, own_v), label='three virtual nodes per server'))
d_vnodes = diagram('virtual-nodes', 'Uneven load and virtual nodes', '3 servers, 12 keys', S4)

# ---------------------------------------------------------------- chapter
chapter = {
    'slug': 'consistent-hashing',
    'title': 'Consistent Hashing',
    'kind': 'concept',
    'blurb': 'Spread keys over servers so that adding or removing one moves only a small slice of them.',
    'readMinutes': 2,
    'recap': [
        {'heading': 'The problem',
         'body': ['To spread data or requests over N servers, the obvious rule is server = hash(key) % N. It is even and cheap, until N changes.',
                  f'Add or lose one server and almost every key maps somewhere new (in the diagram, {MODN_MOVED[0]} of {MODN_MOVED[1]} keys). For a cache that means a storm of misses; for a database it means moving most of the data.']},
        {'heading': 'The core idea',
         'bullets': ['Treat the hash output range as a ring: after the largest value comes 0 again.',
                     'Hash servers onto the ring, and hash keys onto the same ring.',
                     'A key belongs to the first server you reach going clockwise from it.',
                     'When a server joins, it takes only the keys between it and its counter-clockwise neighbour. When it leaves, its keys go to the next server clockwise. Everything else stays put: about k / n keys move.']},
        {'heading': 'Two catches, one fix',
         'bullets': ['Random positions make some arcs much bigger than others, so load is uneven.',
                     'When a server leaves, one neighbour inherits all of its load.',
                     'Virtual nodes fix both: each server gets many positions, from dozens to hundreds. Arcs average out, and a failed server\'s keys spread over many others. Stronger machines can get more virtual nodes.']},
        {'heading': 'Trade-offs',
         'bullets': ['More virtual nodes: smoother load, but a bigger ring to store and a slightly slower lookup (binary search over S × V points).',
                     'It balances keys, not traffic: one very hot key still lands on one server and needs caching, replication or key splitting.']},
        {'heading': 'Where you will see it',
         'bullets': ['Partitioning in Dynamo-style stores such as Amazon DynamoDB and Apache Cassandra.',
                     'Client-side sharding for memcached (the "ketama" scheme), CDNs and load balancers that want sticky routing.',
                     'Replication follows naturally: store each key on the next few distinct servers clockwise.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Why does server = hash(key) % N break when you add or remove a server?',
         'a': 'Changing N changes almost every remainder, so most keys suddenly map to a different server.',
         'bullets': ['Going from N to N + 1 servers moves about N/(N + 1) of the keys.', 'For a cache that is a burst of misses hitting the database; for storage it means migrating most of the data.'],
         'diagram': 'mod-n'},
        {'id': 'c02', 'q': 'What is the hash ring?',
         'a': 'The hash function\'s output range drawn as a circle, so the largest value wraps round to 0. Servers and keys are hashed onto the same ring.',
         'diagram': 'ring'},
        {'id': 'c03', 'q': 'How do you find which server stores a key?',
         'a': 'Hash the key to a position, then walk clockwise to the first server position. If you pass the end, wrap to the first server.',
         'bullets': ['In code: keep server positions in a sorted structure and take the first position ≥ hash(key), or the smallest one if none.'],
         'diagram': 'ring'},
        {'id': 'c04', 'q': 'A new server joins the ring. Which keys move?',
         'a': 'Only the keys between the new server and its counter-clockwise neighbour. They move from the server that used to own that arc to the new one.',
         'bullets': ['Every other key stays where it was.', 'On average about k / n keys move (k keys, n servers).'],
         'diagram': 'add-remove'},
        {'id': 'c05', 'q': 'A server leaves the ring. What happens to its keys?',
         'a': 'They go to the next server clockwise. No other key changes owner.',
         'bullets': ['Without virtual nodes, that single neighbour absorbs the whole extra load.'],
         'diagram': 'add-remove'},
        {'id': 'c06', 'q': 'What are the two weaknesses of the basic ring (one point per server)?',
         'a': 'Uneven partitions, and uneven failover.',
         'bullets': ['Random positions give some servers a much bigger arc, and so more keys, than others.', 'When a server fails, all of its keys land on one neighbour, which may then overload.'],
         'diagram': 'virtual-nodes'},
        {'id': 'c07', 'q': 'What are virtual nodes and what do they fix?',
         'a': 'Each physical server is placed on the ring many times (A#1, A#2, …), so it owns many small arcs instead of one random-sized arc.',
         'bullets': ['Load evens out, because many small arcs average to roughly the same total.', 'A failed server\'s keys spread over many servers instead of one.', 'Give bigger machines more virtual nodes to give them a bigger share.'],
         'diagram': 'virtual-nodes'},
        {'id': 'c08', 'q': 'What does adding more virtual nodes cost?',
         'a': 'More memory for the ring and slightly slower lookups and rebalancing. Balance improves quickly at first and then flattens out, so systems settle on dozens to a few hundred per server.',
         'bullets': ['Lookup is a binary search over servers × virtual nodes points: O(log(S·V)).']},
        {'id': 'c09', 'q': 'Does consistent hashing solve the "hot key" problem?',
         'a': 'No. It spreads keys evenly, but a single very popular key still lives on one server.',
         'bullets': ['Fixes: cache it closer to clients, replicate it to several servers, or split it into sub-keys (key#1 … key#n) and spread reads over them.']},
        {'id': 'c10', 'q': 'How does replication fit on the ring?',
         'a': 'Store each key on its owner plus the next few distinct physical servers clockwise. If the owner fails, the next one already has the data.',
         'bullets': ['Skip virtual nodes of a server you already picked, so the copies land on different machines.']},
        {'id': 'c11', 'q': 'Name real systems that use consistent hashing.',
         'a': 'Dynamo-style databases (Amazon DynamoDB, Apache Cassandra), memcached client libraries, CDNs and load balancers that need sticky routing.',
         'bullets': ['Google\'s Maglev load balancer uses its own variant (Maglev hashing) with the same goal: minimal movement when backends change.']},
    ],
    'diagrams': [d_modn, d_ring, d_change, d_vnodes],
}

write_catalog()
save_chapter(chapter)
