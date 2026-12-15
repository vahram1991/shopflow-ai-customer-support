
from app.knowledge_base.documents import KNOWLEDGE_BASE


def search_knowledge_base(
    query: str,
    limit: int = 3,
):
    normalized_query = query.lower().strip()

    if not normalized_query:
        return []

    results = []

    for document in KNOWLEDGE_BASE:
        score = 0

        searchable_text = (
            document["title"] + " " + document["content"]
        ).lower()

        if normalized_query in searchable_text:
            score += 3

        for keyword in document["keywords"]:
            if keyword.lower() in normalized_query:
                score += 2

        if score > 0:
            results.append({
                "id": document["id"],
                "title": document["title"],
                "content": document["content"],
                "score": score,
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return results[:limit]
