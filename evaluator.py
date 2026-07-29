import json
import time
import logging
import os
from typing import Dict, Any, Tuple, Callable, Optional

from google import genai
from google.genai import types

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None
logger = logging.getLogger(__name__)

def check_rules(summary: str) -> Dict[str, Any]:
    """
    Deterministic rule check to evaluate formatting constraints.
    Currently enforces a 2-3 sentence limit.
    """
    sentences = [s for s in summary.replace('!', '.').replace('?', '.').split('.') if s.strip()]
    sentence_count = len(sentences)
    
    is_valid = 2 <= sentence_count <= 3
    return {
        "pass": is_valid,
        "reason": f"Sentence count ({sentence_count}) is {'within' if is_valid else 'outside'} the 2-3 limit."
    }

def llm_judge(
    input_text: str, 
    summary: str, 
    criteria: str, 
    mock_result: Optional[Dict[str, Any]] = None, 
    use_mock: bool = False
) -> Dict[str, Any]:
    """
    Uses an LLM to evaluate the generated summary against specific qualitative criteria.
    """
    if use_mock:
        return mock_result or {
            "pass": True,
            "reasoning": "Mock judge evaluation executed successfully.",
            "issues": []
        }

    if not client:
        raise ValueError("GEMINI_API_KEY is not set. Cannot run live evaluation.")

    prompt = f"""
    You are an expert, strict evaluator grading an AI-generated summary.
    
    Source Text: {input_text}
    Generated Summary: {summary}
    Evaluation Criteria: {criteria}
    
    Assess if the summary meets the criteria AND accurately reflects the source without introducing hallucinations.
    Return ONLY a valid JSON object matching this schema:
    {{
        "pass": true or false,
        "reasoning": "A brief explanation of why it passed or failed",
        "issues": ["List", "of", "violations", "if", "any"]
    }}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        return json.loads(response.text)
    except Exception as e:
        logger.error(f"LLM Judge execution failed: {e}")
        return {"pass": False, "reasoning": "Judge API request failed.", "issues": [str(e)]}

def measure_execution(func: Callable, *args, **kwargs) -> Tuple[Any, float]:
    """
    Executes a function and returns its result along with the latency in seconds.
    """
    start_timer = time.perf_counter()
    result = func(*args, **kwargs)
    latency = time.perf_counter() - start_timer
    
    return result, latency