"""Turns text into embeddings with a small local model."""

from functools import cache

MODEL_NAME = "BAAI/bge-small-en-v1.5"
DIMENSIONS = 384


@cache
def model():
    """Load the model once, downloading it on first use."""
    from fastembed import TextEmbedding

    return TextEmbedding(MODEL_NAME)


def count_tokens(text):
    """Return how many tokens the model reads from text, which it caps at 512."""
    return len(model().model.tokenizer.encode(text, add_special_tokens=False).ids)


def embed_passages(texts):
    """Return one embedding per text, for storing note sections."""
    return list(model().embed(texts))


def embed_query(text):
    """Return the embedding of a search query."""
    return next(iter(model().query_embed(text)))
