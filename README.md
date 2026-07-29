# PromptGuard

A lightweight evaluation and observability framework for LLM-powered features, built to explore how to systematically test whether an AI system's output is actually reliable, not just whether it "looks right."

## Why I Built This

LLM outputs are non-deterministic: the same prompt can produce a great answer once and a subtly wrong one the next time. Before shipping any AI-powered feature, it matters to have a repeatable way to catch failure modes like hallucination, negation errors, and loss of numerical precision. PromptGuard is a small-scale version of the kind of eval pipeline real teams use before deploying LLM features to production.

## What It Does

1. **System under test**: A simple Gemini-powered summarization function (`app.py`)
2. **Test suite**: 8 test cases (`test_cases.json`), each targeting a specific, known LLM failure mode:
   - Standard comprehension (news, technical, narrative text)
   - Hallucination resistance (a Las Vegas scene mentioning the Eiffel Tower, testing if the model gets confused about location)
   - Negation handling (a statement that a merger is explicitly *not* happening)
   - Numerical precision (financial figures that must be preserved exactly)
   - Distractor resistance (irrelevant details that shouldn't dominate the summary)
   - Ambiguity handling (an outcome that is genuinely unresolved and shouldn't be invented)
3. **Dual evaluation**:
   - Deterministic rule-based checks (fast, cheap, good for hard constraints)
   - LLM-as-judge (a second model call that semantically grades the output against plain-language criteria)
4. **Observability**: Per-call latency tracking, full results exported to `results.csv`

## Key Finding

7 of 8 test cases passed. The one "failure" turned out not to be a model hallucination at all, it was a bug in my own rule-based sentence-counter, which miscounted the decimal point in "$15.4 million" as a sentence boundary. Full writeup in [`report.md`](./report.md).

This was a useful lesson: eval tooling needs to be evaluated too. A naive rule-based check can be just as unreliable as the model it's meant to be checking.

## Tech Stack

- Python
- Google Gemini API (`google-genai` SDK)
- LLM-as-judge pattern for semantic evaluation
- CSV-based telemetry export

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file:
```
GEMINI_API_KEY=your_api_key_here
```

Run the evaluation suite:
```bash
python run_eval.py
```

## Project Structure

```
PromptGuard/
├── app.py              # The summarization function being tested
├── test_cases.json     # 8 test cases targeting specific failure modes
├── evaluator.py         # Rule-based checks + LLM-as-judge evaluation
├── run_eval.py          # Orchestrates the full eval pipeline
├── results.csv           # Generated: detailed per-case results
├── report.md            # Full writeup of findings
└── requirements.txt
```

## What's Next

- Replace naive sentence-splitting with a proper tokenizer
- Add regex-based numerical verification as a dedicated rule-based check
- Expand test coverage with more edge cases
- Track cost per evaluation run alongside latency