from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()


def test_positive_text_scores_positive():
    score = analyzer.polarity_scores(
        "Great earnings, the stock is doing fantastic"
    )["compound"]
    assert score > 0.05


def test_negative_text_scores_negative():
    score = analyzer.polarity_scores(
        "Terrible loss, the company is failing badly"
    )["compound"]
    assert score < -0.05


def test_score_is_within_valid_range():
    score = analyzer.polarity_scores("The market opened today")["compound"]
    assert -1.0 <= score <= 1.0