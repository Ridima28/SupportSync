import math


def hit_rate_at_k(retrieved, relevant, k=5):
    retrieved_top_k = retrieved[:k]

    return float(
        any(chunk in relevant for chunk in retrieved_top_k)
    )


def precision_at_k(retrieved, relevant, k=5):
    retrieved_top_k = retrieved[:k]

    if not retrieved_top_k:
        return 0.0

    relevant_count = sum(
        1 for chunk in retrieved_top_k
        if chunk in relevant
    )

    return relevant_count / k


def recall_at_k(retrieved, relevant, k=5):
    retrieved_top_k = retrieved[:k]

    if not relevant:
        return 0.0

    relevant_count = sum(
        1 for chunk in retrieved_top_k
        if chunk in relevant
    )

    return relevant_count / len(relevant)


def reciprocal_rank(retrieved, relevant):
    for rank, chunk in enumerate(retrieved, start=1):
        if chunk in relevant:
            return 1 / rank

    return 0.0


def dcg_at_k(retrieved, relevant, k=5):
    score = 0.0

    for rank, chunk in enumerate(retrieved[:k], start=1):
        relevance = 1 if chunk in relevant else 0

        score += relevance / math.log2(rank + 1)

    return score


def ndcg_at_k(retrieved, relevant, k=5):
    ideal = dcg_at_k(
        list(relevant),
        relevant,
        k
    )

    if ideal == 0:
        return 0.0

    return dcg_at_k(
        retrieved,
        relevant,
        k
    ) / ideal


def calculate_retrieval_metrics(retrieved, relevant, k=5):
    if not relevant:
        return {
            "hit_rate": None,
            "precision": None,
            "recall": None,
            "mrr": None,
            "ndcg": None
        }

    return {
        "hit_rate": hit_rate_at_k(retrieved, relevant, k),
        "precision": precision_at_k(retrieved, relevant, k),
        "recall": recall_at_k(retrieved, relevant, k),
        "mrr": reciprocal_rank(retrieved, relevant),
        "ndcg": ndcg_at_k(retrieved, relevant, k)
    }