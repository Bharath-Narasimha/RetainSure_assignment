import re
import random
import string
from urllib.parse import urlparse
from typing import Optional

def generate_short_code(length: int = 6) -> str:
    """Generate a random alphanumeric short code."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def validate_url(url: str) -> bool:
    """Validate if the provided string is a valid URL."""
    try:
        # First try to parse as-is
        result = urlparse(url)
        if all([result.scheme, result.netloc]):
            return True
        
        # If no scheme, try with https://
        if not result.scheme and result.path and '.' in result.path:
            # This looks like a domain without scheme
            return True
        
        return False
    except Exception:
        return False

def normalize_url(url: str) -> str:
    """Normalize URL by ensuring it has a scheme."""
    if not url.startswith(('http://', 'https://')):
        return f'https://{url}'
    return url