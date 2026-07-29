import json
import csv
import time
import argparse
from pathlib import Path

from app import summarize
from evaluator import check_rules, llm_judge, measure_execution

def parse_args():
    parser = argparse.ArgumentParser(description="PromptGuard: LLM Evaluation and Observability Pipeline")
    parser.add_argument(
        "--mock", 
        action="store_true", 
        help="Run in offline mock mode to bypass API endpoints and rate limits."
    )
    return parser.parse_args()

def main():
    args = parse_args()
    mode = "MOCK (Offline)" if args.mock else "LIVE API"
    print(f"\n🚀 Initializing PromptGuard Evaluation Suite [{mode}]\n" + "-"*55)

    dataset_path = Path("test_cases.json")
    if not dataset_path.exists():
        print(f"Error: {dataset_path} not found.")
        return

    with dataset_path.open("r", encoding="utf-8") as f:
        test_cases = json.load(f)

    results = []
    passed_evals = 0

    for idx, case in enumerate(test_cases, 1):
        case_id = case["id"]
        input_text = case["input_text"]
        criteria = case["criteria"]
        mock_summary = case.get("mock_summary")
        mock_judge_result = case.get("mock_judge_result")

        print(f"[{idx}/{len(test_cases)}] Evaluating: {case_id}")

        try:
            # 1. Target Execution
            summary, latency = measure_execution(
                summarize, 
                input_text, 
                mock_summary=mock_summary, 
                use_mock=args.mock
            )

            # 2. Rule Check
            rule_result = check_rules(summary)

            # 3. LLM Judge
            judge_result = llm_judge(
                input_text, 
                summary, 
                criteria, 
                mock_result=mock_judge_result, 
                use_mock=args.mock
            )

            rule_pass = rule_result.get("pass", False)
            llm_pass = judge_result.get("pass", False)
            
            if rule_pass and llm_pass:
                passed_evals += 1
                status = "✅ PASS"
            else:
                status = "❌ FAIL"

            issues = " | ".join(judge_result.get("issues", [])) if not llm_pass else ""

            results.append({
                "id": case_id,
                "input_text": input_text,
                "summary": summary,
                "rule_check_pass": rule_pass,
                "llm_judge_pass": llm_pass,
                "issues": issues,
                "latency_seconds": round(latency, 4)
            })
            
            print(f"    ↳ {status} ({latency:.2f}s)")

        except Exception as e:
            print(f"    ↳ ⚠️ ERROR: {e}")
            results.append({
                "id": case_id,
                "input_text": input_text,
                "summary": f"Execution failed: {e}",
                "rule_check_pass": False,
                "llm_judge_pass": False,
                "issues": "Pipeline exception",
                "latency_seconds": 0.0
            })

        # Throttle live requests to respect quotas
        if not args.mock and idx < len(test_cases):
            time.sleep(15)

    # Export Telemetry
    output_path = Path("results.csv")
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "id", "input_text", "summary", "rule_check_pass", 
            "llm_judge_pass", "issues", "latency_seconds"
        ])
        writer.writeheader()
        writer.writerows(results)

    # Print Summary
    print("\n" + "="*55)
    print(" 📊 EVALUATION SUMMARY")
    print("="*55)
    print(f" Total Cases: {len(test_cases)}")
    print(f" Passed:      {passed_evals}")
    print(f" Failed:      {len(test_cases) - passed_evals}")
    print(f" Report:      {output_path.absolute()}")
    print("="*55 + "\n")

if __name__ == "__main__":
    main()