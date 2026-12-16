"""AI basics for software engineers. The full lessons live at learn.shreshthverma.com/ai. Vendor neutral; checked against papers, OWASP 2026 and the MCP spec."""
from techlib import card, topic

COURSE = 'https://learn.shreshthverma.com/ai/'

LLM = topic(
    'ai-llm', 'How LLMs work', 'AI',
    'Next-token prediction, tokens, context window, temperature, transformers and attention, hallucination.',
    'PFS',
    [
        ('The core idea', [
            'An LLM predicts the next token, adds it to the text, and repeats.',
            'It learned patterns from a huge amount of text. It doesn\'t look answers up, so it can be fluent and wrong.',
            'The model itself doesn\'t remember you. The app sends the earlier conversation again each time.',
        ]),
        ('Limits', [
            'The context window is the most tokens it can handle at once, usually counting input and output.',
            'Cost and delay grow with tokens, so send what\'s needed, not everything.',
        ]),
    ],
    [
        ('Token', 'A piece of text: a word, part of one, or a symbol.'),
        ('Parameters', 'The numbers learned in training.'),
        ('Training vs inference', 'Learning the numbers · using them.'),
        ('Temperature', 'Low: predictable. High: more varied.'),
        ('Top-p', 'Choose only from the likeliest tokens that add up to p.'),
        ('Attention', 'Each token weighs which other tokens matter to it.'),
        ('Hallucination', 'A confident answer that isn\'t true.'),
        ('KV cache', 'Keeps earlier attention results, so each new token is cheaper.'),
    ],
    [
        card('How does an LLM produce an answer?',
             'It splits your text into tokens, turns them into vectors, and passes them through many layers that let tokens influence each other. The output is a probability for every possible next token. One is picked, added to the text, and the process repeats until it stops.'),
        card('What is attention, in simple words?',
             'For each token, the model works out how relevant the other tokens are and mixes in their information by that weight. In "the cup fell because it was slippery", it lets "it" draw on "cup". Each token makes a query, and it\'s matched with the keys of the others to weigh their values.'),
        card('What does temperature do? What would you use?',
             'It reshapes the probabilities before picking a token. Low values favour the likeliest token; high values give others more chance. Use low for extraction or classification, higher for brainstorming. Even at 0, don\'t count on identical answers every time.'),
        card('Why do LLMs hallucinate, and how do you reduce it?',
             'They\'re built to produce likely text, not checked facts, and training often rewards a guess over "I don\'t know". Reduce it by giving the facts in the prompt (RAG), allowing "not found" as an answer, asking for sources, checking the output in code, and measuring with tests. You can\'t remove it fully.'),
        card('Why not just paste every document into a big context window?',
             'You pay for every token on each request, it\'s slower, and models can miss details buried in long input. You also can\'t control who sees what. Picking the few relevant passages is usually cheaper and easier to check.', co='PF'),
    ],
    lessons=[('How a language model works', COURSE + 'how-llms-work'), ('Tokens, context and temperature', COURSE + 'tokens-and-sampling'), ('Inside the transformer', COURSE + 'inside-the-transformer')],
)

RAG = topic(
    'ai-rag', 'Embeddings and RAG', 'AI',
    'Embeddings, cosine similarity, vector search, chunking, hybrid search, reranking, RAG vs fine-tuning.',
    'PFS',
    [
        ('Embeddings', [
            'An embedding turns text into a list of numbers. Similar meanings land close together.',
            'So you can search by meaning: "reset password" finds "I can\'t log in".',
        ]),
        ('RAG', [
            'Prepare: split documents into chunks, embed them, store them.',
            'Answer: embed the question, find the closest chunks, put them in the prompt, and answer from them with sources.',
            'Bad answer? Check first whether the right chunk was even found.',
        ]),
    ],
    [
        ('Cosine similarity', 'Compares direction: 1 = same, 0 = unrelated.'),
        ('Chunk', 'A passage small enough to be about one thing.'),
        ('Vector index', 'HNSW or IVF: fast, approximate nearest search.'),
        ('Hybrid search', 'Meaning plus keywords; keywords catch codes and names.'),
        ('Reranker', 'A slower, better model that reorders the top results.'),
        ('Fine-tuning', 'Further training on your examples.'),
        ('LoRA', 'Trains small extra matrices and leaves the big model frozen.'),
        ('pgvector', 'Vector search inside PostgreSQL.'),
    ],
    [
        card('What is RAG and why use it?',
             'Retrieval-augmented generation: find relevant passages first, then give them to the model with the question. The model can use private or fresh information without retraining, and can point to its sources. You update knowledge by updating documents.'),
        card('Walk through building a RAG system.',
             'Offline: collect and clean documents, split them into chunks with a little overlap, embed each, and store the vector with its text and metadata (source, permissions). Online: embed the question, search with permission filters, rerank, build the prompt, generate with citations. Then measure retrieval and answers separately.'),
        card('RAG vs fine-tuning vs better prompting?',
             'Start with prompting: cheapest and quickest. Use RAG when the model lacks facts, or the facts change or are private. Use fine-tuning when it knows enough but you need a steady style, format or narrow skill. They combine well. Fine-tuning is a poor way to add facts that change.'),
        card('How does vector search stay fast with millions of items?',
             'Comparing with every vector is exact but slow. An approximate index such as HNSW builds a graph of neighbours and walks towards the closest ones. It\'s much faster, but may miss a true match now and then. You tune that trade-off.'),
        card('Your RAG bot gives wrong answers. How do you debug it?',
             'Look at the chunks it retrieved. If the right one is missing, fix retrieval: chunk size, hybrid search, reranking, filters. If it\'s there but ignored, fix the prompt or send fewer chunks. If the document itself is old, fix the source. Keep a set of real questions with known answers and rerun it after each change.', co='PF'),
    ],
    lessons=[('Embeddings and vector search', COURSE + 'embeddings'), ('RAG, letting a model use your documents', COURSE + 'rag'), ('Fine-tuning, and when not to', COURSE + 'fine-tuning')],
)

APPS = topic(
    'ai-apps', 'Building with AI', 'AI',
    'Prompting, structured output, tools and agents, MCP, prompt injection, evals, cost and latency.',
    'PF',
    [
        ('Agents', [
            'With tools, the model only asks for a call. Your code decides, runs it and returns the result.',
            'An agent repeats that loop until the task is done. Give it a step limit and few permissions.',
        ]),
        ('Safety', [
            'Treat the model\'s output as untrusted input: validate it.',
            'Prompt injection has no complete fix. Limit what the model can reach, and ask a person before risky actions.',
        ]),
        ('Quality', [
            'Answers vary, so test with a set of examples and a score, not one try.',
        ]),
    ],
    [
        ('System prompt', 'Standing instructions from the app.'),
        ('Few-shot', 'Show a few examples in the prompt.'),
        ('Structured output', 'Make the model follow a JSON schema.'),
        ('MCP', 'An open standard for connecting AI apps to tools and data.'),
        ('Prompt injection', 'Text that tricks the model into following an attacker.'),
        ('Evals', 'Tests for AI quality.'),
        ('Streaming', 'Show tokens as they come, so it feels faster.'),
        ('Prompt caching', 'Reuse the work on an unchanged start of the prompt.'),
    ],
    [
        card('How does tool calling work?',
             'You describe your functions to the model: name, purpose, parameters. If it needs one, it replies with the function name and arguments as JSON. Your code checks and runs it, then sends the result back, and the model continues. The model never runs anything itself.'),
        card('What is an AI agent? When should you not use one?',
             'A model in a loop: decide the next step, use a tool, read the result, repeat. It suits tasks where the steps can\'t be known ahead. If the steps are fixed, write normal code with one model call where needed: it\'s cheaper, faster and easier to test.'),
        card('What is prompt injection, and how do you defend against it?',
             'Direct: the user tells the model to ignore its rules. Indirect: a web page or email the model reads contains hidden instructions. Filters help but aren\'t enough. Give tools the least access needed, enforce permissions in your code, keep untrusted text clearly marked, and require approval for risky actions. It\'s number one in OWASP\'s 2026 LLM list.'),
        card('How do you test a feature whose answers vary?',
             'Build a set of real inputs with expected results. Check what you can in code: valid JSON, right category, correct source. For open text, use a rubric scored by people, or by another model that you\'ve compared with people. Run it on every prompt or model change, and watch live feedback.'),
        card('How would you cut the cost and delay of an LLM feature?',
             'Send fewer tokens, use a smaller model for easy requests, cache repeated answers and shared prompt starts, limit output length, and batch work that can wait. Stream the answer so it feels quick. Set timeouts and a fallback, as with any remote service.', co='PF'),
    ],
    lessons=[('Prompting and structured output', COURSE + 'prompting'), ('Tools, agents and MCP', COURSE + 'tools-and-agents'), ('Quality and safety', COURSE + 'quality-and-safety'), ('AI in production', COURSE + 'ai-in-production')],
)

TOPICS = [LLM, RAG, APPS]
