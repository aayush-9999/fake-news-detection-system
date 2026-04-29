# backend/services/twitter_extractor.py

import requests
import re

GETXAPI_KEY = "get-x-api-0b2ea52593431cf8a5d7307ab95da84e38fe99dde7607e27"  # sign up free at getxapi.com

HEADERS = {
    "Authorization": f"Bearer {GETXAPI_KEY}"
}

BASE_URL = "https://api.getxapi.com"


# ============================================
# HELPER — Extract Tweet ID from URL
# ============================================
def extract_tweet_id(url: str):
    """
    Extracts tweet ID from any Twitter/X URL format:
    https://twitter.com/user/status/1234567890
    https://x.com/user/status/1234567890
    """
    match = re.search(r"status/(\d+)", url)
    if match:
        return match.group(1)
    return None


# ============================================
# METHOD 1 — Single Tweet by URL or ID
# ============================================
def get_tweet_by_url(url: str):
    """
    Pass a full tweet URL:
    https://x.com/elonmusk/status/1234567890
    """
    tweet_id = extract_tweet_id(url)
    if not tweet_id:
        print("❌ Could not extract tweet ID from URL")
        return None

    return get_tweet_by_id(tweet_id)


def get_tweet_by_id(tweet_id: str):
    """
    Fetch a single tweet by its ID
    Cost: $0.001 per call
    """
    try:
        response = requests.get(
            f"{BASE_URL}/twitter/tweet/details",
            params={"tweetId": tweet_id},
            headers=HEADERS,
            timeout=10
        )

        if response.status_code != 200:
            print(f"❌ API error: {response.status_code} — {response.text}")
            return None

        data = response.json()

        if "error" in data:
            print(f"❌ API returned error: {data['error']}")
            return None

        tweet = data.get("tweet", data)  # handle both response formats

        result = {
            "id":         tweet.get("id") or tweet.get("tweet_id"),
            "text":       tweet.get("text") or tweet.get("full_text"),
            "author":     tweet.get("author", {}).get("userName") or tweet.get("user", {}).get("screen_name"),
            "likes":      tweet.get("likeCount") or tweet.get("favorite_count", 0),
            "retweets":   tweet.get("retweetCount") or tweet.get("retweet_count", 0),
            "replies":    tweet.get("replyCount") or tweet.get("reply_count", 0),
            "created_at": tweet.get("createdAt") or tweet.get("created_at"),
            "url":        f"https://x.com/{tweet.get('author', {}).get('userName', '')}/status/{tweet.get('id', tweet_id)}"
        }

        print(f"✅ Tweet fetched: @{result['author']} — {len(result['text'])} chars")
        return result

    except Exception as e:
        print(f"❌ get_tweet_by_id failed: {e}")
    return None


# ============================================
# METHOD 2 — Get Tweets from User Timeline
# ============================================
def get_user_tweets(username: str, count: int = 20):
    """
    Fetch latest tweets from a user's timeline
    Cost: $0.001 per call (~20 tweets per call)
    """
    try:
        response = requests.get(
            f"{BASE_URL}/twitter/user/tweets",
            params={"userName": username},
            headers=HEADERS,
            timeout=10
        )

        if response.status_code != 200:
            print(f"❌ API error: {response.status_code} — {response.text}")
            return []

        data = response.json()

        if "error" in data:
            print(f"❌ API returned error: {data['error']}")
            return []

        tweets = data.get("tweets", [])
        print(f"✅ Fetched {len(tweets)} tweets from @{username}")
        return tweets

    except Exception as e:
        print(f"❌ get_user_tweets failed: {e}")
    return []


# ============================================
# METHOD 3 — Search Tweets by Keyword
# ============================================
def search_tweets(query: str, product: str = "Latest"):
    """
    Search tweets by keyword/hashtag/operator
    product: "Latest" or "Top"
    Cost: $0.001 per call (~20 tweets per call)
    """
    try:
        response = requests.get(
            f"{BASE_URL}/twitter/tweet/advanced_search",
            params={"q": query, "product": product},
            headers=HEADERS,
            timeout=10
        )

        if response.status_code != 200:
            print(f"❌ API error: {response.status_code} — {response.text}")
            return []

        data = response.json()

        if "error" in data:
            print(f"❌ API returned error: {data['error']}")
            return []

        tweets = data.get("tweets", [])
        print(f"✅ Found {len(tweets)} tweets for query: '{query}'")
        return tweets

    except Exception as e:
        print(f"❌ search_tweets failed: {e}")
    return []


# ============================================
# MAIN — Smart extractor (detects URL type)
# ============================================
def extract_twitter_text(input_str: str):
    """
    Smart function — auto detects:
    - Tweet URL  → fetches that specific tweet
    - @username  → fetches their latest tweets
    - keyword    → searches tweets
    """
    print(f"\n--- TWITTER REQUEST ---\nInput: {input_str}")

    # Case 1: It's a tweet URL
    if "twitter.com" in input_str or "x.com" in input_str:
        tweet = get_tweet_by_url(input_str)
        if tweet:
            return tweet["text"]
        return None

    # Case 2: It's a @username
    if input_str.startswith("@"):
        username = input_str.lstrip("@")
        tweets = get_user_tweets(username)
        if tweets:
            # Return all tweet texts joined
            return " | ".join([t.get("text", "") for t in tweets if t.get("text")])
        return None

    # Case 3: It's a keyword/hashtag — search
    tweets = search_tweets(input_str)
    if tweets:
        return " | ".join([t.get("text", "") for t in tweets if t.get("text")])
    return None