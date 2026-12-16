"""
Build the Tech deck: python3 scripts/content/tech/build.py

Writes content/tech/catalog.json and content/tech/chapters/<slug>.json from the topic modules,
in the order Browse lists them.
"""
import java_concurrency
import java_core
import java_modern
import frontend
import networks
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
    *frontend.TOPICS,           # React ×2, Next.js, Postgres, MongoDB
    *networks.TOPICS,           # computer networks ×9
]

if __name__ == '__main__':
    build(TOPICS)
