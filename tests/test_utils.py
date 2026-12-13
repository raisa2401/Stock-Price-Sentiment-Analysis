from datetime import datetime, timezone
from email.utils import format_datetime

import utils


def make_article(title, description="", published_at=None):
    article = {"title": title, "description": description}
    if published_at:
        article["publishedAt"] = published_at
    return article


def make_post(title, created_utc, score=0):
    return {
        "title": title,
        "body": "",
        "score": score,
        "num_comments": 0,
        "created_utc": created_utc,
        "subreddit": "stocktwits",
    }


def test_empty_list_returns_zero_score():
    score, labels, data = utils.compute_weighted_sentiment([])
    assert score == 0
    assert labels == []
    assert data == []


def test_positive_article_is_labelled_positive():
    articles = [make_article("Company posts great record profits, shares soar")]
    score, labels, data = utils.compute_weighted_sentiment(articles)
    assert score > 0.05
    assert labels == ["Positive"]


def test_negative_article_is_labelled_negative():
    articles = [make_article("Terrible losses, company is failing badly")]
    score, labels, data = utils.compute_weighted_sentiment(articles)
    assert score < -0.05
    assert labels == ["Negative"]


def test_duplicate_titles_are_counted_once():
    same = make_article("Great news for investors")
    score, labels, data = utils.compute_weighted_sentiment([same, same])
    assert len(data) == 1


def test_article_without_title_is_skipped():
    score, labels, data = utils.compute_weighted_sentiment([make_article("")])
    assert data == []


def test_older_article_gets_lower_weight_than_fresh_one():
    fresh_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    articles = [
        make_article("Fresh great news for investors", published_at=fresh_time),
        make_article("Old great news for investors", published_at="2020-01-01T00:00:00Z"),
    ]
    score, labels, data = utils.compute_weighted_sentiment(articles)
    weights = {item["title"]: item["weight"] for item in data}
    assert (
        weights["Old great news for investors"]
        < weights["Fresh great news for investors"]
    )


def test_google_news_date_format_is_weighted_by_age():
    fresh_time = format_datetime(datetime.now(timezone.utc), usegmt=True)
    articles = [
        make_article("Fresh great news for investors", published_at=fresh_time),
        make_article(
            "Old great news for investors",
            published_at="Wed, 01 Jan 2020 00:00:00 GMT",
        ),
    ]
    score, labels, data = utils.compute_weighted_sentiment(articles)
    weights = {item["title"]: item["weight"] for item in data}
    assert (
        weights["Old great news for investors"]
        < weights["Fresh great news for investors"]
    )


def test_older_reddit_post_has_smaller_weighted_score():
    text = "Great news, the stock is fantastic"
    fresh = make_post(text, datetime.now(timezone.utc).timestamp())
    old = make_post(text, datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp())
    fresh_avg = utils.compute_reddit_sentiment([fresh])[0]
    old_avg = utils.compute_reddit_sentiment([old])[0]
    assert 0 < old_avg < fresh_avg


def test_reddit_counts_positive_negative_and_neutral_posts():
    posts = [
        make_post("Great fantastic gains", None),
        make_post("Terrible awful loss", None),
        make_post("The market opened", None),
    ]
    avg, positive, negative, neutral, total = utils.compute_reddit_sentiment(posts)
    assert positive == 1
    assert negative == 1
    assert neutral == 1
    assert total == 3