"""v2.4 query understanding with show-back (experimental, Step 2). Default OFF; not used by the app or v2.3."""
from .clients import AnthropicMessagesClient, ClientError, GeminiClient, MockClient, RateLimiter, make_client  # noqa: F401
from .core import cache_key, retrieval_text, showback, understand  # noqa: F401
from .prompt import PROMPT_VERSION  # noqa: F401
