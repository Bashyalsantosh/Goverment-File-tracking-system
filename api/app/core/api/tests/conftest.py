import os

# app.core.config import हुनुअघि सेट हुनुपर्छ (सबैभन्दा माथि)
os.environ.setdefault(
    "JWT_SECRET", "test-secret-not-for-production-0123456789abcdef"
)