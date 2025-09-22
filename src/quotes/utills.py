import hashlib

def generate_quote_hash(author: str, quote: str) -> str:
    """
    Generates a unique SHA-256 hash for a quote.

    The hash is based on a combination of the author's name (in lowercase)
    and the quote text to ensure that the same quote by the same author
    always produces the same hash, facilitating uniqueness checks.

    Args:
        author (str): The author of the quote.
        quote (str): The text of the quote.

    Returns:
        str: The resulting SHA-256 hash as a hexadecimal string.
    """
    unique_string = f"{author.lower()}:{quote}"
    return hashlib.sha256(unique_string.encode('utf-8')).hexdigest()