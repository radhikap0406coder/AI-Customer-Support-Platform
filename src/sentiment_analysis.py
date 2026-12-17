
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Create sentiment analyzer
analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(message):
    scores = analyzer.polarity_scores(message)

    compound_score = scores["compound"]

    if compound_score >= 0.05:
        sentiment = "Positive"

    elif compound_score <= -0.05:
        sentiment = "Negative"

    else:
        sentiment = "Neutral"

    return {
        "sentiment": sentiment,
        "sentiment_score": compound_score
    }


# Test
if __name__ == "__main__":
    messages = [
        "Thank you, your service is excellent!",
        "I want to know my order status.",
        "I am extremely frustrated with this delay."
    ]

    for message in messages:
        result = analyze_sentiment(message)

        print("\nMessage:", message)
        print("Result:", result)
