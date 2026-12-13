# Stock Price Sentiment Analysis (Nexus)

A Streamlit dashboard that analyses market sentiment for stocks and shows it alongside price information.

## How It Works

1. Collects news from NewsAPI and social posts from StockTwits.
2. Scores the text with VADER, giving recent items more weight.
3. Blends the scores: 60% news, 40% social.
4. Shows a BUY, SELL or HOLD signal based on set thresholds.

## Tech Stack

- Python
- Streamlit
- VADER
- NewsAPI and StockTwits

## Project Structure

- `app.py` - main Streamlit application
- `utils.py` - helper functions
- `page_modules/` - individual dashboard pages
- `sentiment_history.json` - stored sentiment history

## Setup

1. Clone the repository:
   `git clone https://github.com/raisa2401/Stock-Price-Sentiment-Analysis.git`
2. Go into the folder:
   `cd Stock-Price-Sentiment-Analysis`
3. Install dependencies:
   `pip install -r requirements.txt`
4. Add `NEWSAPI_KEY = "your-key"` to `.streamlit/secrets.toml` (never commit this file).
5. Run the app:
   `streamlit run app.py`

## DevOps Progress

**Done**
- Version control with Git and GitHub (branches and pull requests)

**Planned**
- CI pipeline with Jenkins
- Containerization with Docker
- Deployment on Kubernetes
- Infrastructure with Terraform and Ansible
- Monitoring with Prometheus and Grafana

## Disclaimer

This is a student project. Its signals are not financial advice.
