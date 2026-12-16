"""
Build the Tech deck: python3 scripts/content/tech/build.py

Writes content/tech/catalog.json and content/tech/chapters/<slug>.json from the topic modules,
in the order Browse lists them.
"""
import ai
import backend
import dbms
import devops
import java_concurrency
import java_core
import java_modern
import javascript
import frontend
import networks
import os_basics
import spring
import sql
from techlib import build

TOPICS = [
    *java_core.TOPICS,          # basics, collections
    *java_concurrency.TOPICS,   # concurrency
    *java_modern.TOPICS,        # streams, JVM, modern Java
    *java_core.TOPICS_LATE,     # generics
    *spring.TOPICS,
    *sql.TOPICS,
    *dbms.TOPICS,               # database theory and internals ×4
    *javascript.TOPICS,         # JavaScript, TypeScript
    *frontend.TOPICS,           # React ×2, Next.js, Postgres, MongoDB
    *backend.TOPICS,            # microservices, Kafka, Redis
    *devops.TOPICS,             # Docker, Kubernetes, CI/CD
    *networks.TOPICS,           # computer networks ×9
    *os_basics.TOPICS,          # operating systems ×3
    *ai.TOPICS,                 # AI ×3
]

if __name__ == '__main__':
    build(TOPICS)
