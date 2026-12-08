"""Chapter 10: Design a Notification System (design chapter)."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
PUSH, SMS, EMAIL = 20_000_000, 3_000_000, 10_000_000
total = PUSH + SMS + EMAIL
avg = total / 86_400
peak = avg * 5

# ---------------------------------------------------------------- diagram 1: sending a push notification
L, R = 70, 262
NODES = [node('svc', 'Order service', L, 40), node('notif', 'Notification API', L, 150, w=120), node('db', 'User + device DB', R, 150, 'db', w=120),
         node('queue', 'iOS push queue', L, 260, 'cache', w=120), node('workers', 'Workers', L, 370), node('apns', 'APNs', R, 370), node('phone', 'iPhone', R, 470, 'client')]
S1 = Steps()
play_flow(S1, NODES, [
    H(1, 'svc', 'notif'), H(2, 'notif', 'db'), H(3, 'db', 'notif', reply=True), H(4, 'notif', 'queue'), H(5, 'notif', 'svc', reply=True),
    H(6, 'queue', 'workers'), H(7, 'workers', 'apns'), H(8, 'apns', 'phone'), H(9, 'workers', 'workers', note='log: sent'),
], 'push notification',
    'An order ships, and the order service wants to tell the customer. Each channel (iOS, Android, SMS, email) has its own queue and workers.',
    ['The order service calls POST /v1/notify {user_id, template: "shipped", channels}.',
     'The notification API checks auth and rate limits, then looks up the user\'s device tokens and notification settings (cached).',
     'User 42 has an iPhone token and allows push for order updates.',
     'It renders the template and puts the message on the iOS push queue.',
     'It answers 202 Accepted right away. Sending happens asynchronously.',
     'A worker takes the message off the queue.',
     'The worker sends it to Apple Push Notification service with the device token.',
     'APNs delivers it to the phone.',
     'The worker records the result in the notification log (for retries, dedupe and analytics).'])
d_push = diagram('push-flow', 'Sending a push notification', 'order shipped → user 42\'s iPhone', S1)

# ---------------------------------------------------------------- diagram 2: retries and dedupe
S2 = Steps()
log = []
S2.add('Third-party providers fail sometimes, and queues can deliver a message twice. The notification log makes both safe.',
       text('notification log', 'event_id → status, attempts'))
log.append(('evt-981', 'try 1: APNs timeout'))
S2.add('Event evt-981, try 1: APNs times out. The worker records the failure and puts the message back with a delay.',
       mp('notification log', log, {'evt-981': 'bad'}), attempt=1)
log[-1] = ('evt-981', 'try 2 (after 2 s): APNs timeout')
S2.add('Try 2 after 2 s: still failing. Back off exponentially: 4 s, 8 s… up to a limit.', mp('notification log', log, {'evt-981': 'bad'}), attempt=2)
log[-1] = ('evt-981', 'try 3 (after 4 s): sent ✓')
S2.add('Try 3 succeeds. Status becomes "sent".', mp('notification log', log, {'evt-981': 'good'}), attempt=3)
S2.add('Later the queue redelivers evt-981 (at-least-once delivery). The worker sees it is already sent and drops it: no duplicate buzz on the phone.',
       mp('notification log', log, {'evt-981': 'compare'}), text('dedupe', 'if log[event_id] == sent: skip'))
S2.add('After too many failures, the message moves to a dead-letter queue and an alert fires, rather than retrying forever.',
       mp('notification log', log + [('evt-990', 'try 6: failed → dead-letter queue')], {'evt-990': 'bad'}))
d_retry = diagram('retries', 'Retries and dedupe', 'event evt-981', S2)

chapter = {
    'slug': 'notification-system', 'title': 'Design a Notification System', 'kind': 'design',
    'blurb': 'Send push, SMS and email reliably at scale: queues per channel, third-party providers, retries, and respecting user settings.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Services across the company need to notify users (order shipped, payment due, new message) by iOS push, Android push, SMS and email, reliably and without spamming.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{PUSH // 1_000_000}M push + {SMS // 1_000_000}M SMS + {EMAIL // 1_000_000}M emails a day ≈ {avg:,.0f}/s on average, maybe {peak:,.0f}/s at peaks (campaigns).']},
        {'heading': 'The core design',
         'bullets': ['Notification API (auth, rate limiting, validation) behind a load balancer.', 'User/device info and settings in a database with a cache.',
                     'One message queue per channel; workers send through providers: APNs, FCM, an SMS gateway, an email service.', 'A notification log for retries, dedupe and analytics.']},
        {'heading': 'Reliability', 'bullets': ['Queues decouple producers from slow providers.', 'Retry with exponential backoff; dead-letter queue after too many failures.', 'At-least-once delivery + dedupe by event id ≈ exactly once for the user.']},
        {'heading': 'Respect the user', 'bullets': ['Opt-out settings per channel and type; rate limits per user; templates for consistent content.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Which third-party services send notifications for each channel?',
         'a': 'iOS push: Apple Push Notification service (APNs). Android push: Firebase Cloud Messaging (FCM). SMS: providers like Twilio. Email: providers like SendGrid or Mailchimp, or your own mail servers.'},
        {'id': 'c02', 'q': 'What does a push provider need to deliver a notification?',
         'a': 'A device token (registered when the user installs the app and grants permission) and a payload (title, body, extra data).', 'diagram': 'push-flow'},
        {'id': 'c03', 'q': 'Why put message queues between the API and the senders?',
         'a': 'They absorb bursts, let each channel scale its workers separately, and stop a slow or failing provider (say SMS) from blocking the others.', 'diagram': 'push-flow'},
        {'id': 'c04', 'q': 'Why does the API return 202 Accepted instead of waiting for delivery?',
         'a': 'Delivery goes through queues and slow third parties. The caller should not wait; it gets an acceptance and the system delivers asynchronously.', 'diagram': 'push-flow'},
        {'id': 'c05', 'q': 'How do you handle a provider that fails or times out?',
         'a': 'Record the failure, requeue with exponential backoff, and after a maximum number of attempts move the message to a dead-letter queue and alert.', 'diagram': 'retries'},
        {'id': 'c06', 'q': 'Can you guarantee exactly-once delivery? What do you do instead?',
         'a': 'Not end to end. Use at-least-once delivery and dedupe: before sending, check the event id in the notification log and skip if already sent.', 'diagram': 'retries'},
        {'id': 'c07', 'q': 'How do user preferences fit in?',
         'a': 'A settings table (user, channel, type, opted in) is checked before enqueueing; users can turn off categories or channels.'},
        {'id': 'c08', 'q': 'How do you keep from spamming users?',
         'a': 'Per-user rate limits on how many notifications they receive, batching or digesting low-priority ones, and honouring quiet hours.'},
        {'id': 'c09', 'q': 'What should you monitor?',
         'a': 'Queue depth (add workers when it grows), send success and failure rates per provider, latency, and user events (open, click, unsubscribe) for analytics.'},
        {'id': 'c10', 'q': 'Why use templates?',
         'a': 'Many notifications share a format. Templates keep content consistent, reduce errors, and save time; parameters fill in the details.'},
    ],
    'design': {
        'prompt': 'Design a system that sends push, SMS and email notifications for many internal services.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Which channels, how many, how fast?',
             'bullets': ['iOS/Android push, SMS, email; triggered by services or scheduled; users can opt out.', 'Soft real time: a short delay is fine under load; no lost notifications.',
                         f'~{total / 1e6:.0f}M a day ≈ {avg:,.0f}/s, peaks ~{peak:,.0f}/s.']},
            {'title': 'API and data model', 'prompt': 'What do callers send; what is stored?',
             'bullets': ['POST /v1/notify {to: user_ids, template, params, channels} → 202.', 'users, devices (user_id, token, platform), settings (user_id, channel, type, opt_in).', 'notification_log (event_id, user, channel, status, attempts, timestamps).']},
            {'title': 'High-level design', 'prompt': 'Draw the path of one notification.',
             'bullets': ['Services → notification API → settings/device lookup (cache + DB).', 'Per-channel queues → workers → APNs/FCM/SMS/email → device.'], 'diagram': 'push-flow'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Reliability and scale.',
             'bullets': ['Retries with backoff, dead-letter queue; dedupe by event id.', 'Scale workers per queue on queue depth; horizontal API servers.',
                         'Rate limits and opt-outs; templates; analytics events.', 'Security: only authenticated services may send (appKey/secret).'], 'diagram': 'retries'},
        ],
    },
    'diagrams': [d_push, d_retry],
}

write_catalog()
save_chapter(chapter)
