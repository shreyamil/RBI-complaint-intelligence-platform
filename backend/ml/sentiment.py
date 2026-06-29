"""
Sentiment analysis using NLTK's VADER lexicon.
Downloads the lexicon automatically on first use if not already present.
"""
import nltk

try:
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
except ImportError:
    SentimentIntensityAnalyzer = None

_analyzer = None


def _get_analyzer():
    global _analyzer
    if _analyzer is None:
        try:
            nltk.data.find("sentiment/vader_lexicon.zip")
        except LookupError:
            nltk.download("vader_lexicon", quiet=True)
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        _analyzer = SentimentIntensityAnalyzer()
    return _analyzer


def analyze_sentiment(text: str) -> str:
    """Returns 'Positive', 'Neutral', or 'Negative'."""
    if not text or not text.strip():
        return "Neutral"
    scores = _get_analyzer().polarity_scores(text)
    compound = scores["compound"]
    if compound >= 0.05:
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    return "Neutral"
