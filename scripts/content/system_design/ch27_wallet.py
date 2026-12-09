"""Chapter 27: Design a Digital Wallet (design chapter). Volume 2."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
TPS = 1_000_000
OPS_PER_TRANSFER = 2        # debit one account, credit another
NODE_TPS = 1_000            # one relational DB node, transactions per second (conservative)
nodes = TPS * OPS_PER_TRANSFER // NODE_TPS

# event sourcing, run for real
state = {'A': 100, 'B': 0}
events = []


def apply(e):
    _, frm, to, amt = e
    state[frm] -= amt
    state[to] += amt


for cmd in [('transfer', 'A', 'B', 30), ('transfer', 'A', 'B', 50), ('transfer', 'A', 'B', 40)]:
    _, frm, to, amt = cmd
    if state[frm] >= amt:          # validate the command, then record the event
        events.append(cmd)
        apply(cmd)
final = dict(state)
assert final == {'A': 20, 'B': 80}

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: a transfer across shards (saga / TC/C)
N1 = [node('app', 'Wallet service', L, 40, w=124), node('coord', 'Transaction coordinator', R, 40, w=148),
      node('sa', 'Shard 1 (account A)', L, 150, 'db', w=136), node('sb', 'Shard 2 (account B)', R, 150, 'db', w=136)]
S1 = Steps()
play_flow(S1, N1, [H(1, 'app', 'coord'), H(2, 'coord', 'sa'), H(3, 'coord', 'sb'), H(4, 'coord', 'app', reply=True)],
          'move ₹30 from A to B',
          f'At {TPS:,} transfers/s, accounts are spread over ≈ {nodes:,} database shards, so a transfer usually touches two of them. A local transaction can\'t cover both.',
          ['The wallet service asks the coordinator to move ₹30 from A to B.',
           'Try / phase 1: on shard 1, reserve ₹30 from A (A\'s balance can\'t drop below zero).',
           'On shard 2, prepare the ₹30 credit to B. Both phases succeed, so confirm both. If either fails, cancel what was done (compensate).',
           'The coordinator records the transfer as complete. Options: 2PC (locks held while waiting), TC/C or a saga (compensating steps, no long locks).'])
d_transfer = diagram('transfer', 'A transfer across shards', '₹30 from A to B', S1)

# ---------------------------------------------------------------- diagram 2: event sourcing
S2 = Steps()
S2.add('Event sourcing: keep the list of events that changed the state, not just the current balances. Start: A has ₹100, B ₹0.', mp('state', [('A', 100), ('B', 0)]))
S2.add('A command arrives: transfer ₹30 from A to B. Validate it against the current state (A has enough), then record an event.',
       arr(['A→B 30'], {0: 'good'}, label='event list (append only)', indices=False), mp('state', [('A', 70), ('B', 30)]))
S2.add('Transfer ₹50: valid, recorded, applied.', arr(['A→B 30', 'A→B 50'], {1: 'good'}, label='event list', indices=False), mp('state', [('A', 20), ('B', 80)]))
S2.add('Transfer ₹40: A only has ₹20, so the command is rejected and no event is written.', arr(['A→B 30', 'A→B 50'], label='event list', indices=False),
       text('rejected', 'A→B 40: insufficient balance'))
S2.add(f'Replaying the events from the start always gives the same balances (A {final["A"]}, B {final["B"]}): perfect audit history, and state can be rebuilt at any point in time.',
       mp('replayed state', final.items(), {'A': 'good', 'B': 'good'}))
d_es = diagram('event-sourcing', 'Event sourcing', 'three transfer commands', S2)

chapter = {
    'slug': 'digital-wallet', 'title': 'Design a Digital Wallet', 'kind': 'design',
    'blurb': 'A million transfers a second between accounts on different shards: distributed transactions, event sourcing and reproducible balances.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': [f'Users hold balances and transfer money to each other ({TPS:,} transfers/s). Balances must always be correct, and auditors must be able to reproduce any past balance.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{TPS:,} transfers/s × {OPS_PER_TRANSFER} account updates = {TPS * OPS_PER_TRANSFER:,} writes/s.',
                     f'At ~{NODE_TPS:,} transactions/s per database node, that is ≈ {nodes:,} shards: transfers cross shards.']},
        {'heading': 'The core design',
         'bullets': ['Accounts sharded by account ID; a transfer is a distributed transaction across two shards.',
                     'Options: 2PC (simple, locks held, coordinator is a weak point), TC/C (try-confirm/cancel at the business level), saga (steps with compensations).',
                     'Event sourcing: commands are validated into events; balances are derived by applying events in order.']},
        {'heading': 'Key decisions',
         'bullets': ['Event sourcing gives reproducibility: replay the event list to rebuild any past state.',
                     'CQRS: one side writes events; read models (balances, statements) are built from them.',
                     'Replicate the event list with Raft so a node failure loses nothing.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Snapshots so replay doesn\'t start from the beginning.', 'Partition the event log by account for parallelism.',
                     'Idempotency on every command.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Digital wallet: why can\'t a transfer just be one database transaction?',
         'a': 'At this scale accounts are spread over many shards, and the two accounts are usually on different ones. A local transaction can\'t cover both, so you need a distributed transaction.', 'diagram': 'transfer'},
        {'id': 'c02', 'q': 'Two-phase commit: how does it work, and what is its weakness?',
         'a': 'A coordinator asks every participant to prepare (lock and promise), then tells them all to commit. Locks are held across the round trip, and if the coordinator dies mid-way, participants are stuck.'},
        {'id': 'c03', 'q': 'TC/C vs saga?',
         'a': 'TC/C: Try reserves on every side, then Confirm all or Cancel all; parallel, at the business level. Saga: run steps in order; on failure, run compensating steps in reverse. Both avoid long database locks.'},
        {'id': 'c04', 'q': 'What is event sourcing?',
         'a': 'Store the sequence of events that changed state (A→B ₹30) rather than only current values. Commands are validated into events; state is the result of applying them in order.', 'diagram': 'event-sourcing'},
        {'id': 'c05', 'q': 'Why does event sourcing suit a wallet?',
         'a': 'Replaying the events always reproduces the same balances, so any past balance can be rebuilt and audited, and bugs can be fixed by replaying.', 'diagram': 'event-sourcing',
         'followUp': ('Doesn\'t replay get slow?', 'Take periodic snapshots of state and replay only the events after the latest snapshot.')},
        {'id': 'c06', 'q': 'What is CQRS?',
         'a': 'Command Query Responsibility Segregation: writes go through one path (commands → events); reads come from separate models built from those events, each shaped for its queries.'},
        {'id': 'c07', 'q': 'How do you make the event list survive a node failure?',
         'a': 'Replicate it with a consensus protocol such as Raft: an event counts as written once a majority of replicas have it.'},
    ],
    'design': {
        'prompt': 'Design a digital wallet that supports a million balance transfers per second.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What must always be true?',
             'bullets': ['Transfers between accounts; correct balances; reproducible history for audit.', f'{TPS:,} transfers/s → ≈ {nodes:,} shards.']},
            {'title': 'Data model', 'prompt': 'What is stored?',
             'bullets': ['Accounts sharded by ID; or an event list per partition plus derived balances (event sourcing).']},
            {'title': 'High-level design', 'prompt': 'How does a transfer cross shards?',
             'bullets': ['Wallet service → coordinator → shards, with 2PC, TC/C or a saga.'], 'diagram': 'transfer'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Distributed transaction options.', 'Event sourcing, CQRS, snapshots.', 'Raft replication of the event list.'], 'diagram': 'event-sourcing'},
        ],
    },
    'diagrams': [d_transfer, d_es],
}

write_catalog()
save_chapter(chapter)
