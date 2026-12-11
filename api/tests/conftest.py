import os

# app.core.config import हुनुअघि सेट हुनुपर्छ (यो फाइलको सबैभन्दा माथि)
os.environ.setdefault(
    "JWT_SECRET", "test-secret-not-for-production-0123456789abcdef"
)
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://test:test@localhost:5432/test",
)
