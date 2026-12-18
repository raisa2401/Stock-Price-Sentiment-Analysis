# Stock Price Sentiment Analysis (Nexus)

A Streamlit dashboard that analyses market sentiment for stocks and shows it alongside price information.

## How It Works

1. Collects news headlines (NewsAPI, Google News) and social posts (StockTwits).
2. Scores the text with VADER. Recent items count more: an item's weight halves every 24 hours, with a minimum weight of 0.1.
3. Blends the scores: 60% news, 40% social.
4. Shows a signal based on the blended score:
   - **BUY** if the score is above +0.10
   - **SELL** if the score is below -0.10
   - **HOLD** otherwise

## Tech Stack

- Python
- Streamlit
- VADER (vaderSentiment)
- NewsAPI and StockTwits
- SQLite (local sentiment history)
- pytest

## Project Structure

- `app.py` - main Streamlit application
- `utils.py` - data fetching, sentiment scoring and database helpers
- `page_modules/` - individual dashboard pages
- `tests/` - pytest unit tests
- `requirements.txt` - runtime dependencies
- `requirements-dev.txt` - runtime dependencies plus test tools

## Setup

1. Clone the repository:
   `git clone https://github.com/raisa2401/Stock-Price-Sentiment-Analysis.git`
2. Go into the folder:
   `cd Stock-Price-Sentiment-Analysis`
3. Create and activate a virtual environment (Windows):
   `python -m venv venv`
   `venv\Scripts\activate`
4. Install dependencies:
   `pip install -r requirements.txt`
5. Add `NEWSAPI_KEY = "your-key"` to `.streamlit/secrets.toml` (never commit this file). You can also set `NEWSAPI_KEY` as an environment variable.
6. Run the app:
   `streamlit run app.py`

## Running the Tests

Install the test tools, then run pytest:

```
pip install -r requirements-dev.txt
python -m pytest -v
```

The tests cover sentiment scoring, duplicate and empty-title handling, and the recency weighting for news and social posts.

## DevOps Progress

**Done**
- Version control with Git and GitHub (branches and pull requests)
- Unit tests with pytest

**Planned**
- CI pipeline with Jenkins
- Containerization with Docker
- Deployment on Kubernetes
- Infrastructure with Terraform and Ansible
- Monitoring with Prometheus and Grafana

## Disclaimer

This is a student project. Its signals are not financial advice.

