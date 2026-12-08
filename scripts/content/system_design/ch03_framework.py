"""Chapter 3: A Framework for System Design Interviews (concept chapter)."""
from sdlib import Steps, diagram, intervals, mp, text, save_chapter, write_catalog

# ---------------------------------------------------------------- diagram 1: the four steps on a 45-minute clock
PHASES = [(0, 8, '1 scope'), (8, 20, '2 design'), (20, 38, '3 deep dive'), (38, 45, '4 wrap')]
NOTES = [
    'Understand the problem and agree on scope: users, features, scale, constraints. Ask, do not assume.',
    'Propose a high-level design: APIs, main components, data flow, rough numbers. Get the interviewer to agree before going deeper.',
    'Deep dive into the 2–3 parts that matter most for this problem (or that the interviewer points at): bottlenecks, data model, trade-offs.',
    'Wrap up: recap the design, name the weak spots and what you would do next (monitoring, failure cases, scaling the next 10×).',
]
S1 = Steps()
S1.add('A 45-minute interview, split into four steps. The minutes are a guide, not a rule.',
       intervals([(a, b, l) for a, b, l in PHASES], label='minutes'))
for i, ((a, b, l), note) in enumerate(zip(PHASES, NOTES)):
    S1.add(f'Step {i + 1}, about {b - a} min: {note}',
           intervals([(x, y, z) for x, y, z in PHASES], {i: 'active', **{j: 'done' for j in range(i)}}, cursor=a, label='minutes'), minutes=f'{a}–{b}')
d_clock = diagram('steps', 'The four steps on the clock', '45 minutes', S1)

# ---------------------------------------------------------------- diagram 2: scoping questions, applied
Q = [('Who uses it?', 'mobile + web, consumers'), ('Core features?', 'post, follow, see a feed'),
     ('How many users?', '50M daily active'), ('Read/write mix?', 'reads ≫ writes'),
     ('Feed order?', 'newest first, for now'), ('Media?', 'text + images'), ('Existing stack?', 'start fresh')]
S2 = Steps()
S2.add('Example prompt: "Design a social feed." Before drawing anything, turn the vague prompt into a clear scope.',
       text('prompt', 'Design a social feed'))
asked = []
for q, a in Q:
    asked.append((q, a))
    S2.add(f'Ask: {q} → "{a}".', mp('agreed scope', asked, {q: 'active'}))
S2.add('Write the agreed scope where both of you can see it. Now the numbers and the design have something to stand on.',
       mp('agreed scope', asked))
d_scope = diagram('scoping', 'Scoping questions, applied', '"Design a social feed"', S2)

chapter = {
    'slug': 'interview-framework', 'title': 'A Framework for System Design Interviews', 'kind': 'concept',
    'blurb': 'A repeatable 4-step plan for a 45-minute design interview: scope, sketch, dig in, wrap up.',
    'readMinutes': 2,
    'recap': [
        {'heading': 'What is being tested', 'body': ['Not a perfect answer: how you clarify a vague problem, reason about trade-offs, collaborate, and steer a design under time pressure.']},
        {'heading': 'The four steps',
         'bullets': ['1. Understand and scope (≈ 5–10 min): ask about users, features, scale, constraints.',
                     '2. High-level design and buy-in (≈ 10–15 min): APIs, boxes, data flow, rough estimates.',
                     '3. Deep dive (≈ 10–25 min): the hardest or most important components.',
                     '4. Wrap up (≈ 3–5 min): recap, bottlenecks, failures, what comes next.']},
        {'heading': 'Habits that help', 'bullets': ['Think out loud and check in often.', 'Offer options with trade-offs, then pick one.', 'Treat the interviewer as a teammate; take hints.']},
        {'heading': 'Common mistakes', 'bullets': ['Jumping into a solution before scoping.', 'Going deep on one box too early.', 'Silence, or arguing for one "right" answer.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Name the four steps of a system design interview and their rough time share (45 min).',
         'a': 'Scope (5–10), high-level design with buy-in (10–15), deep dive (10–25), wrap-up (3–5).', 'diagram': 'steps'},
        {'id': 'c02', 'q': 'What should you ask in the first step?',
         'a': 'Who the users are and on which platforms; the must-have features; scale (users, traffic, data growth); read/write mix; constraints like existing tech or latency targets.', 'diagram': 'scoping'},
        {'id': 'c03', 'q': 'Why is jumping straight to a solution a red flag?',
         'a': 'It shows you design without understanding the problem. Scope changes the design: a feed for 1,000 users and one for 50 million are different systems.'},
        {'id': 'c04', 'q': 'What belongs in the high-level design step?',
         'a': 'The main APIs, a box diagram of components (clients, load balancer, services, storage, caches, queues), how a request flows, and rough numbers that justify the shape.',
         'bullets': ['Ask the interviewer whether the plan looks right before diving deeper.']},
        {'id': 'c05', 'q': 'How do you choose what to deep dive into?',
         'a': 'The part that is hardest or most specific to this problem (feed fan-out, ID generation, consistency), or whatever the interviewer steers you towards. Do not polish easy parts.', 'diagram': 'steps'},
        {'id': 'c06', 'q': 'What should a good wrap-up cover?',
         'a': 'A short recap, known bottlenecks and failure cases, how you would monitor it, and what changes at the next 10× of scale.'},
        {'id': 'c07', 'q': 'What are good habits during the interview?',
         'a': 'Think out loud, state assumptions, offer two options and their trade-offs before picking one, check in regularly, and treat the interviewer as a teammate.'},
        {'id': 'c08', 'q': 'What are common mistakes?',
         'a': 'Over-engineering, ignoring the numbers, staying silent, getting stuck on one component, and defending one answer instead of discussing trade-offs.'},
        {'id': 'c09', 'q': 'The interviewer says "assume whatever you want". What do you do?',
         'a': 'Make reasonable assumptions explicitly, write them down, and say how the design would change if they were different.', 'diagram': 'scoping'},
    ],
    'diagrams': [d_clock, d_scope],
}

write_catalog()
save_chapter(chapter)
