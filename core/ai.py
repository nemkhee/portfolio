from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def similar_projects(project, limit=2):
    """Content-based recommendations using TF-IDF and cosine similarity."""
    others = list(project.__class__.objects.select_related("category").exclude(pk=project.pk))
    if not others:
        return []

    documents = [
        f"{item.title} {item.summary} {item.problem} {item.approach} "
        f"{item.category.name} {item.stack}"
        for item in [project, *others]
    ]

    try:
        matrix = TfidfVectorizer().fit_transform(documents)
        scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    except ValueError:
        return []

    ranked = sorted(zip(others, scores), key=lambda pair: pair[1], reverse=True)
    return [(item, round(float(score) * 100)) for item, score in ranked[:limit]]
