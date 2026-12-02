# Stock Price Sentiment Analysis (Nexus)

A Streamlit dashboard that analyses market sentiment for stocks
and shows it alongside price information.

## Tech Stack
- Python
- Streamlit

## Project Structure
- app.py - main Streamlit application
- utils.py - helper functions
- page_modules/ - individual dashboard pages
- sentiment_history.json - stored sentiment history

## Setup
1. Clone the repository:
   git clone https://github.com/raisa2401/Stock-Price-Sentiment-Analysis.git
2. Install dependencies:
   pip install -r requirements.txt
3. Add your NewsAPI key as NEWSAPI_KEY in .streamlit/secrets.toml
   (never commit this file).
4. Run the app:
   streamlit run app.py

## DevOps Roadmap
- [x] Version control with Git and GitHub
- [ ] CI pipeline with Jenkins
- [ ] Containerization with Docker
- [ ] Deployment on Kubernetes
- [ ] Infrastructure with Terraform and Ansible
- [ ] Monitoring with Prometheus and Grafana