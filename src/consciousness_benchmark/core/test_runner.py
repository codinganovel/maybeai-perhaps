"""Test runner for executing benchmark tests."""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from .test_loader import TestItem, TestLoader
from ..models.anthropic_client import AnthropicClient

console = Console()


class TestRunner:
    """Runs benchmark tests against AI models."""

    def __init__(self, test_loader: TestLoader, client: AnthropicClient, results_dir: Path):
        """
        Initialize the test runner.

        Args:
            test_loader: Test loader instance.
            client: Model client instance.
            results_dir: Directory to save results.
        """
        self.test_loader = test_loader
        self.client = client
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)

    def run_all_tests(
        self,
        categories: Optional[list[str]] = None,
        test_ids: Optional[list[str]] = None,
    ) -> dict:
        """
        Run all tests (or subset if specified).

        Args:
            categories: List of categories to run (e.g., ["comprehension"]). None = all.
            test_ids: List of specific test IDs to run (e.g., ["C1", "C2"]). None = all.

        Returns:
            Results dict with test responses and metadata.
        """
        # Load tests
        all_tests = self.test_loader.load_all_tests()

        # Filter by categories if specified
        if categories:
            all_tests = [t for t in all_tests if t.category in categories]

        # Filter by test IDs if specified
        if test_ids:
            all_tests = [t for t in all_tests if t.item_id in test_ids]

        if not all_tests:
            console.print("[red]No tests found matching criteria![/red]")
            return {}

        console.print(f"\n[bold cyan]Running {len(all_tests)} tests...[/bold cyan]\n")

        # Initialize results
        results = {
            "metadata": {
                "model": self.client.model,
                "temperature": self.client.temperature,
                "max_tokens": self.client.max_tokens,
                "timestamp": datetime.now().isoformat(),
                "total_tests": len(all_tests),
            },
            "responses": [],
        }

        # Run tests with progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("[cyan]Testing model...", total=len(all_tests))

            for test_item in all_tests:
                progress.update(task, description=f"[cyan]Testing {test_item.item_id}...")

                try:
                    response = self._run_single_test(test_item)
                    results["responses"].append(response)
                except Exception as e:
                    console.print(f"[red]Error on {test_item.item_id}: {e}[/red]")
                    results["responses"].append(
                        {
                            "test_id": test_item.item_id,
                            "category": test_item.category,
                            "error": str(e),
                            "response": None,
                        }
                    )

                progress.advance(task)

        # Save results
        output_file = self._save_results(results)
        console.print(f"\n[green]✓ Results saved to: {output_file}[/green]\n")

        return results

    def _run_single_test(self, test_item: TestItem) -> dict:
        """
        Run a single test item.

        Args:
            test_item: The test item to run.

        Returns:
            Response dict with test results.
        """
        # Generate response from model
        api_response = self.client.generate(prompt=test_item.prompt)

        # Build response record
        return {
            "test_id": test_item.item_id,
            "category": test_item.category,
            "title": test_item.title,
            "prompt": test_item.prompt,
            "response": api_response["content"],
            "correct_answer": test_item.correct_answer,
            "item_category": test_item.item_category,
            "api_metadata": {
                "model": api_response["model"],
                "input_tokens": api_response["input_tokens"],
                "output_tokens": api_response["output_tokens"],
                "stop_reason": api_response["stop_reason"],
            },
        }

    def _save_results(self, results: dict) -> Path:
        """
        Save results to JSON file.

        Args:
            results: Results dict.

        Returns:
            Path to saved file.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_name = results["metadata"]["model"].replace("/", "_")
        filename = f"{model_name}_{timestamp}.json"
        output_file = self.results_dir / filename

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        return output_file

    def load_results(self, results_file: Path) -> dict:
        """
        Load previously saved results.

        Args:
            results_file: Path to results JSON file.

        Returns:
            Results dict.
        """
        with open(results_file, "r", encoding="utf-8") as f:
            return json.load(f)
