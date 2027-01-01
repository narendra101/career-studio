"""Rank independent local search signals using reciprocal rank fusion."""
from collections import defaultdict
import re

RRF_K = 60
CANDIDATES = 40
SEARCH_NOISE=set('experience professional work using projects project mention evidence skills skill where use used responsibilities resume relevant role requiring examples example say find show involve involving'.split())

def fts_query(question, stop=()):
    # Quote every token so user text never becomes FTS syntax.
    words = list(dict.fromkeys(w for w in re.findall(r'[\w]+', question.casefold())
                               if len(w) > 1 and w not in stop and w not in SEARCH_NOISE))[:32]
    return ' OR '.join('"' + w.replace('"', '""') + '"' for w in words)

def fuse(sparse, bm25, dense=None, limit=6):
    """Return document indices. Dense scores are optional normalized cosines."""
    if limit <= 0: return []
    def order(scores):
        return sorted((i for i,s in enumerate(scores) if s > 0),
                      key=lambda i:(-scores[i], i))[:CANDIDATES]
    lexical=order(sparse)
    keyword=list(bm25)[:CANDIDATES]
    semantic=order(dense) if dense is not None else []
    # Fall back explicitly when the embedding service is unavailable.
    weights=(0.70,0.20,0.10) if semantic else (0.0,0.65,0.35)
    scores=defaultdict(float)
    for weight,ranking in zip(weights,(semantic,keyword,lexical)):
        for rank,index in enumerate(ranking,1):
            scores[index]+=weight/(RRF_K+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:limit]
