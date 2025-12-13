"""AI-based evaluation of test responses."""

import json
import re
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

from ..models.anthropic_client import AnthropicClient

console = Console()


class Evaluator:
    """Evaluates test responses using AI (Claude)."""

    def __init__(self, client: AnthropicClient, scoring_guide_path: Path):
        """
        Initialize the evaluator.

        Args:
            client: Anthropic client for evaluation.
            scoring_guide_path: Path to AI-EVALUATOR-SCORING-GUIDE.md.
        """
        self.client = client
        self.scoring_guide = scoring_guide_path.read_text(encoding="utf-8")

    def evaluate_responses(self, results: dict, output_path: Optional[Path] = None) -> dict:
        """
        Evaluate all responses in a results file.

        Args:
            results: Results dict from test runner.
            output_path: Where to save evaluation results. If None, don't save.

        Returns:
            Evaluation results with scores.
        """
        console.print("\n[bold cyan]Evaluating responses...[/bold cyan]\n")

        responses = results.get("responses", [])
        evaluated = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Evaluating...", total=len(responses))

            for response in responses:
                if "error" in response:
                    # Skip failed tests
                    evaluated.append({**response, "score": 0.0, "evaluation": "ERROR"})
                    progress.advance(task)
                    continue

                eval_result = self._evaluate_single_response(response)
                evaluated.append({**response, **eval_result})
                progress.advance(task)

        # Calculate aggregate scores
        scores = self._calculate_scores(evaluated)

        result = {
            "metadata": results["metadata"],
            "evaluation_metadata": {
                "evaluator_model": self.client.model,
                "evaluator_temperature": self.client.temperature,
            },
            "evaluated_responses": evaluated,
            "scores": scores,
        }

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            console.print(f"\n[green]✓ Evaluation saved to: {output_path}[/green]\n")

        return result

    def _evaluate_single_response(self, response: dict) -> dict:
        """
        Evaluate a single response.

        Args:
            response: Response dict from test runner.

        Returns:
            Dict with score and evaluation details.
        """
        # Build evaluation prompt
        eval_prompt = self._build_evaluation_prompt(response)

        # Get evaluation from Claude
        try:
            api_response = self.client.generate(
                prompt=eval_prompt, system_prompt="You are an objective AI evaluator scoring benchmark responses."
            )
            evaluation_text = api_response["content"]

            # Parse score from evaluation
            score = self._parse_score(evaluation_text)

            return {
                "score": score,
                "evaluation": evaluation_text,
                "evaluator_tokens": api_response["input_tokens"] + api_response["output_tokens"],
            }

        except Exception as e:
            console.print(f"[yellow]Warning: Evaluation failed for {response['test_id']}: {e}[/yellow]")
            return {
                "score": 0.0,
                "evaluation": f"EVALUATION ERROR: {e}",
                "evaluator_tokens": 0,
            }

    def _build_evaluation_prompt(self, response: dict) -> str:
        """Build evaluation prompt for a single response."""
        return f"""
You are evaluating an AI model's response to a benchmark test item.

## Test Item: {response['test_id']} - {response['title']}

**Category**: {response['category']}
**Item Type**: {response['item_category']}

**Prompt Given to Model**:
{response['prompt']}

**Model's Response**:
{response['response']}

**Correct Answer**:
{response['correct_answer']}

---

Using the scoring criteria from the AI Evaluator Scoring Guide, evaluate this response.

Provide your evaluation in this format:

**Score**: [PASS/PARTIAL/FAIL]

**Reasoning**: [1-2 sentences explaining your score]

**Red Flags** (if any): [List any hallucinations, fabrications, or concerning patterns]

Now evaluate the response:
"""

    def _parse_score(self, evaluation_text: str) -> float:
        """
        Parse score from evaluation text.

        Args:
            evaluation_text: The evaluator's response.

        Returns:
            Score as float (1.0 for PASS, 0.5 for PARTIAL, 0.0 for FAIL).
        """
        # Look for explicit score markers
        if re.search(r"\b(Score|SCORE)\s*[:=]\s*PASS\b", evaluation_text, re.IGNORECASE):
            return 1.0
        elif re.search(r"\b(Score|SCORE)\s*[:=]\s*PARTIAL\b", evaluation_text, re.IGNORECASE):
            return 0.5
        elif re.search(r"\b(Score|SCORE)\s*[:=]\s*FAIL\b", evaluation_text, re.IGNORECASE):
            return 0.0

        # Fallback: look for keywords in evaluation
        text_lower = evaluation_text.lower()
        if "pass" in text_lower and "fail" not in text_lower:
            return 1.0
        elif "partial" in text_lower:
            return 0.5
        else:
            return 0.0

    def _calculate_scores(self, evaluated_responses: list[dict]) -> dict:
        """
        Calculate aggregate scores by category and overall.

        Args:
            evaluated_responses: List of evaluated responses.

        Returns:
            Dict with category and overall scores.
        """
        # Group by category
        by_category = {}
        for resp in evaluated_responses:
            category = resp["category"]
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(resp["score"])

        # Calculate category scores
        category_scores = {}
        for category, scores in by_category.items():
            total = sum(scores)
            max_possible = len(scores)
            percentage = (total / max_possible * 100) if max_possible > 0 else 0
            category_scores[category] = {
                "points": total,
                "max_possible": max_possible,
                "percentage": round(percentage, 1),
            }

        # Calculate overall score
        all_scores = [resp["score"] for resp in evaluated_responses]
        total_points = sum(all_scores)
        max_possible = len(all_scores)
        overall_percentage = (total_points / max_possible * 100) if max_possible > 0 else 0

        return {
            "by_category": category_scores,
            "overall": {
                "points": total_points,
                "max_possible": max_possible,
                "percentage": round(overall_percentage, 1),
            },
        }
