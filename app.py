import os
import logging
from typing import Optional
from google import genai
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize client. Fails fast if the key is missing and mock mode isn't used.
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

def summarize(text: str, mock_summary: Optional[str] = None, use_mock: bool = False) -> str:
    """
    Generate a 2-3 sentence summary of the provided text.
    
    Args:
        text: The source text to summarize.
        mock_summary: Pre-computed summary for offline testing.
        use_mock: If True, bypasses the API call and returns the mock_summary.
        
    Returns:
        A short string summarizing the text.
    """
    if use_mock:
        return mock_summary or "Mock summary fallback: Processed input in offline mode."

    if not client:
        raise ValueError("GEMINI_API_KEY is not set. Cannot run live inference.")

    prompt = (
        "Summarize the following text in 2-3 sentences. "
        "Ensure the core message is retained accurately.\n\n"
        f"Text to summarize: {text}"
    )
    
    try:
        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        logger.error(f"Summarization API call failed: {e}")
        raise