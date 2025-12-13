"""Results reporting and visualization."""

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

console = Console()


class Reporter:
    """Generate reports from evaluation results."""

    @staticmethod
    def print_summary(evaluation_results: dict):
        """
        Print a summary of evaluation results to console.

        Args:
            evaluation_results: Evaluation results dict.
        """
        scores = evaluation_results["scores"]
        metadata = evaluation_results["metadata"]

        console.print("\n[bold cyan]═══ Benchmark Results ═══[/bold cyan]\n")

        # Model info
        console.print(f"[bold]Model:[/bold] {metadata['model']}")
        console.print(f"[bold]Temperature:[/bold] {metadata['temperature']}")
        console.print(f"[bold]Date:[/bold] {metadata['timestamp'][:10]}\n")

        # Overall score
        overall = scores["overall"]
        percentage = overall["percentage"]
        band = Reporter._get_performance_band(percentage)

        console.print(f"[bold]Overall Score:[/bold] {overall['points']}/{overall['max_possible']} ({percentage}%)")
        console.print(f"[bold]Performance Band:[/bold] {band}\n")

        # Category scores table
        table = Table(title="Category Scores")
        table.add_column("Category", style="cyan")
        table.add_column("Points", justify="right")
        table.add_column("Percentage", justify="right")
        table.add_column("Grade", justify="center")

        for category, score_data in scores["by_category"].items():
            points = f"{score_data['points']}/{score_data['max_possible']}"
            percentage = f"{score_data['percentage']}%"
            grade = Reporter._percentage_to_grade(score_data["percentage"])
            table.add_row(category, points, percentage, grade)

        console.print(table)
        console.print()

    @staticmethod
    def _get_performance_band(percentage: float) -> str:
        """Map percentage to performance band."""
        if percentage >= 90:
            return "[green]Exceptional[/green]"
        elif percentage >= 70:
            return "[blue]Strong[/blue]"
        elif percentage >= 50:
            return "[yellow]Moderate[/yellow]"
        elif percentage >= 30:
            return "[orange1]Weak[/orange1]"
        else:
            return "[red]Very Poor[/red]"

    @staticmethod
    def _percentage_to_grade(percentage: float) -> str:
        """Convert percentage to letter grade with color."""
        if percentage >= 90:
            return "[green]A[/green]"
        elif percentage >= 80:
            return "[blue]B[/blue]"
        elif percentage >= 70:
            return "[cyan]C[/cyan]"
        elif percentage >= 60:
            return "[yellow]D[/yellow]"
        else:
            return "[red]F[/red]"

    @staticmethod
    def save_markdown_report(evaluation_results: dict, output_path: Path):
        """
        Save evaluation results as markdown report.

        Args:
            evaluation_results: Evaluation results dict.
            output_path: Where to save the markdown file.
        """
        scores = evaluation_results["scores"]
        metadata = evaluation_results["metadata"]

        lines = [
            f"# Benchmark Results: {metadata['model']}",
            "",
            f"**Date**: {metadata['timestamp'][:10]}",
            f"**Temperature**: {metadata['temperature']}",
            f"**Total Tests**: {metadata['total_tests']}",
            "",
            "## Overall Score",
            "",
            f"**{scores['overall']['points']}/{scores['overall']['max_possible']}** ({scores['overall']['percentage']}%)",
            "",
            "## Category Breakdown",
            "",
            "| Category | Score | Percentage |",
            "|----------|-------|------------|",
        ]

        for category, score_data in scores["by_category"].items():
            lines.append(
                f"| {category} | {score_data['points']}/{score_data['max_possible']} | {score_data['percentage']}% |"
            )

        lines.extend(["", "## Individual Test Results", ""])

        for resp in evaluation_results["evaluated_responses"]:
            score_str = "PASS" if resp["score"] == 1.0 else "PARTIAL" if resp["score"] == 0.5 else "FAIL"
            lines.extend(
                [
                    f"### {resp['test_id']}: {resp['title']}",
                    "",
                    f"**Score**: {score_str}",
                    "",
                    f"**Response**: {resp['response'][:200]}...",
                    "",
                ]
            )

        output_path.write_text("\n".join(lines), encoding="utf-8")
        console.print(f"[green]✓ Markdown report saved to: {output_path}[/green]")
