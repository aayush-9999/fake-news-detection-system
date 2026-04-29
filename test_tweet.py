# test_twitter.py
from backend.services.twitter_extractor import extract_twitter_text

tests = [
    # Single tweet URL
    "https://x.com/elonmusk/status/1234567890",
    # Username
    "@narendramodi",
    # Keyword search
    "india pakistan ceasefire",
    # Hashtag
    "#FakeNews",
]

for test in tests:
    print(f"\nTesting: {test}")
    text = extract_twitter_text(test)
    if text:
        print(f"✅ Got text: {text[:200]}")
    else:
        print("❌ Failed")