"""Chapter 26: Design a Payment System (design chapter). Volume 2."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
TXN_DAY = 1_000_000
tps = TXN_DAY / 86_400
AMOUNT = 2_499     # rupees

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: pay-in flow
N1 = [node('buyer', 'Buyer', L, 40, 'client'), node('pay', 'Payment service', R, 40, w=136),
      node('exec', 'Payment executor', R, 150, w=136), node('psp', 'PSP', R, 260, 'client'),
      node('wallet', 'Wallet', L, 150, 'db'), node('ledger', 'Ledger', L, 260, 'db')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'buyer', 'pay'), H(2, 'pay', 'exec'), H(3, 'exec', 'psp'), H(4, 'psp', 'exec', reply=True), H(5, 'pay', 'wallet'), H(6, 'pay', 'ledger'),
], 'a checkout',
    f'A buyer pays ₹{AMOUNT:,} for an order. We never handle card numbers: a payment service provider (PSP) does.',
    ['Checkout creates a payment event with an idempotency key (the order\'s payment ID) and stores it with status NOT_STARTED.',
     'The payment service sends each payment order to the payment executor, status EXECUTING.',
     'The executor registers the payment with the PSP using the same idempotency key; the buyer enters card details on the PSP\'s hosted page.',
     'The PSP charges the card and reports the result (also later by webhook). Status becomes SUCCESS.',
     f'The seller\'s wallet balance goes up by ₹{AMOUNT:,}.',
     'The ledger records the movement as two entries that balance (double-entry).'],
    extras={6: ([mp('ledger entries', [('buyer account', f'debit ₹{AMOUNT:,}'), ('seller account', f'credit ₹{AMOUNT:,}')])], {})})
d_payin = diagram('pay-in', 'A checkout (pay-in)', f'₹{AMOUNT:,} order', S1)

# ---------------------------------------------------------------- diagram 2: retries without double charges
S2 = Steps()
S2.add('The executor sends "charge ₹2,499" with idempotency key pay_8f2. The PSP charges the card, but the response is lost in a timeout.',
       mp('PSP records', [('pay_8f2', 'charged ₹2,499')]), text('executor', 'timeout: did it work?'))
S2.add('The executor retries with the same key. The PSP sees pay_8f2 already done and returns the original result instead of charging again.',
       mp('PSP records', [('pay_8f2', 'charged ₹2,499 (returned again)')], {'pay_8f2': 'good'}))
S2.add('Retries use exponential backoff. Errors that won\'t go away (card declined) go to a dead-letter queue instead of looping forever.',
       mp('retry plan', [('try 1', 'now'), ('try 2', '+1 s'), ('try 3', '+2 s'), ('try 4', '+4 s'), ('give up', '→ dead-letter queue')]))
S2.add('Every night, reconciliation compares our ledger with the PSP\'s settlement file. Any mismatch is fixed automatically or flagged for finance.',
       mp('reconciliation', [('pay_8f2', 'ledger ✓ PSP ✓'), ('pay_9a1', 'ledger ✓ PSP ✗ → investigate')], {'pay_9a1': 'bad'}))
d_retry = diagram('retries', 'Retries and reconciliation', 'a lost response', S2)

chapter = {
    'slug': 'payment-system', 'title': 'Design a Payment System', 'kind': 'design',
    'blurb': 'Move money correctly: payment service, executor and PSP, a double-entry ledger, idempotent retries and reconciliation.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['An e-commerce site takes payments from buyers (pay-in) and pays sellers (pay-out). Throughput is modest; correctness is everything: no lost money, no double charges, and every rupee accounted for.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{TXN_DAY / 1e6:.0f}M transactions a day ≈ {tps:.0f} per second. Easy for throughput; the design is about reliability.']},
        {'heading': 'The core design',
         'bullets': ['Payment service records payment events and orders; the payment executor talks to a PSP; card data stays with the PSP (hosted page).',
                     'A wallet holds merchants\' balances; a double-entry ledger records every movement.',
                     'Status machine per payment: NOT_STARTED → EXECUTING → SUCCESS / FAILED.']},
        {'heading': 'Key decisions',
         'bullets': ['Exactly-once in practice = retries (at-least-once) + idempotency keys at every hop.',
                     'Synchronous calls for the PSP; asynchronous (Kafka) for wallet, ledger and analytics updates.',
                     'Nightly reconciliation with PSP settlement files catches what slips through.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Handling PSP webhooks that arrive late, twice or out of order.', 'Fraud checks before charging.',
                     'Pay-out to sellers through a separate provider; refunds as reverse ledger entries.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Payment system: walk through a checkout.',
         'a': 'Payment service stores the payment with an idempotency key → executor registers it with the PSP → buyer pays on the PSP\'s hosted page → PSP reports success → update the seller\'s wallet and record ledger entries.', 'diagram': 'pay-in'},
        {'id': 'c02', 'q': 'Why use a PSP\'s hosted payment page?',
         'a': 'Card details never touch your servers, so you avoid most of the PCI DSS compliance burden and the risk of storing card numbers.'},
        {'id': 'c03', 'q': 'A charge request times out. How do you retry without charging twice?',
         'a': 'Send the same idempotency key on every attempt. The PSP recognises it and returns the original result instead of charging again.', 'diagram': 'retries'},
        {'id': 'c04', 'q': 'What is a double-entry ledger, and why use one?',
         'a': 'Every movement is two entries of equal amount: a debit on one account and a credit on another, so the books always sum to zero. Errors show up as imbalances, and history is never edited.'},
        {'id': 'c05', 'q': 'What is reconciliation, and why is it needed?',
         'a': 'Comparing your records with the PSP\'s and the bank\'s (daily settlement files). Networks fail, webhooks get lost; reconciliation finds mismatches and fixes or flags them.', 'diagram': 'retries'},
        {'id': 'c06', 'q': 'How do you handle a payment that keeps failing?',
         'a': 'Retry transient errors with exponential backoff; send permanent failures (declined card) or exhausted retries to a dead-letter queue for investigation.'},
        {'id': 'c07', 'q': 'How do you get "exactly once" in payments?',
         'a': 'You can\'t guarantee a message is delivered exactly once, so combine at-least-once delivery (retries) with idempotent processing (dedupe by key) at each step.'},
    ],
    'design': {
        'prompt': 'Design the payment system for an e-commerce site like Amazon.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What flows, and what matters most?',
             'bullets': ['Pay-in from buyers, pay-out to sellers, via PSPs; refunds.', f'≈ {tps:.0f} tps; reliability, correctness and auditability over speed.']},
            {'title': 'API and data model', 'prompt': 'Which calls and tables?',
             'bullets': ['POST /payments {checkout_id, orders[], idempotency key}; GET /payments/{id}.',
                         'payment_event, payment_order(id, amount, status, idempotency key), wallet, ledger entries.']},
            {'title': 'High-level design', 'prompt': 'Sketch pay-in.', 'bullets': ['Payment service → executor → PSP; wallet and ledger updates after success.'],
             'diagram': 'pay-in'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Idempotency and retries.', 'Sync vs async between services.', 'Reconciliation.', 'Webhooks, fraud, refunds.'], 'diagram': 'retries'},
        ],
    },
    'diagrams': [d_payin, d_retry],
}

write_catalog()
save_chapter(chapter)
