# PromptGuard: Evaluation Report

## What This Is

PromptGuard is a lightweight evaluation and observability framework for LLM-powered features. It tests a simple summarization function against 8 hand-crafted test cases, each designed to probe a specific, known failure mode in language models: hallucination, negation handling, numerical precision, distractor resistance, and ambiguity handling.

Every test case is scored two ways:
- **Rule-based checks** — deterministic, fast checks (e.g., sentence count limits)
- **LLM-as-judge** — a second model call that semantically evaluates the summary against plain-language criteria, checking for accuracy and hallucination

The pipeline also records latency per call, since response time matters for real product UX, not just correctness.

## Results

**7 of 8 test cases passed both rule-based and LLM-judge evaluation.**

The one case that did not fully pass was `numerical-precision`, which tested whether the model preserved exact figures ($15.4M, $12.1M, 34%) from a financial summary without rounding or misremembering them.

## The Interesting Part

On inspection, the LLM's actual output was accurate. The generated summary correctly preserved all three figures exactly as given in the source text, and the LLM judge correctly scored it as a pass.

The failure was in my own rule-based checker, not the model. My sentence-count check used naive string splitting on periods (`.`) to count sentences. The presence of a decimal number like "$15.4 million" caused the period in the number to be miscounted as a sentence boundary, producing an incorrect sentence count and a false failure.

## What This Taught Me

Building an eval framework surfaced a lesson that's easy to miss when only testing the model: **the evaluation tooling itself needs to be evaluated.** A naive rule-based check can be just as unreliable as the LLM it's meant to be checking, especially when it relies on simple heuristics like splitting on punctuation, which breaks immediately on real-world text containing decimals, abbreviations, or initials.

This mirrors a real production concern: teams shipping LLM features need to trust their eval pipeline's verdicts, and a broken or naive check can either mask real model failures or produce false alarms that erode trust in the evaluation system, either of which slows down iteration.

## Next Steps

- Replace naive string-splitting in `check_rules()` with a proper sentence tokenizer (e.g., `nltk.sent_tokenize`) or a regex pattern that correctly distinguishes sentence-ending periods from decimal points and abbreviations
- Add a dedicated rule-based numerical-verification check that extracts all numbers from the source and summary via regex and directly compares them, rather than relying solely on the LLM judge for numerical accuracy
- Expand the test suite with more edge cases (multi-entity texts, conflicting information, longer source documents)
- Track cost per evaluation run alongside latency, to understand the tradeoff between eval thoroughness and API spend at scale