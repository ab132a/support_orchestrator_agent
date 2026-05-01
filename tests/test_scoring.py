from app.utils.text import jaccard_similarity, keyword_score


def test_keyword_score() -> None:
    score = keyword_score("api token 401 callback failed", ["api", "401", "token"])
    assert score > 0.5


def test_jaccard_similarity() -> None:
    score = jaccard_similarity("production api 401 webhook", "api webhook 401 failure")
    assert score > 0.2
