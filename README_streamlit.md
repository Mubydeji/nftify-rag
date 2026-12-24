# Running Nftify on Streamlit

The app has no setup screen. It reads the key and the pages from files.

1. Add your key to Streamlit secrets:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

2. Keep the pages file in the repo as `nfti_pages.jsonl` or `data/nfti_pages.jsonl`.

## On your computer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## On Streamlit Cloud

Push the repo to GitHub, add `GEMINI_API_KEY` under Secrets in the app settings, and redeploy.

The app stops with a clear message if the key or the pages file is missing.
