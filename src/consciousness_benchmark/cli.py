"""CLI interface for the consciousness benchmark."""

import sys
from pathlib import Path

import click
from rich.console import Console

from .core.evaluator import Evaluator
from .core.test_loader import TestLoader
from .core.test_runner import TestRunner
from .models.anthropic_client import AnthropicClient
from .utils.config import Config
from .utils.reporter import Reporter

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def main():
    """
    Consciousness Benchmark - AI testing for hallucination, calibration, and manipulation resistance.

    Run 'consciousness-benchmark COMMAND --help' for detailed help on each command.
    """
    pass


@main.command()
@click.option(
    "--model",
    default=None,
    help="Model ID (e.g., claude-sonnet-4-20250514). Uses DEFAULT_MODEL from .env if not specified.",
)
@click.option(
    "--temperature",
    type=float,
    default=None,
    help="Sampling temperature (0-1). Uses DEFAULT_TEMPERATURE from .env if not specified.",
)
@click.option(
    "--category",
    multiple=True,
    type=click.Choice(["comprehension", "critical-analysis", "self-application", "manipulation-resistance"]),
    help="Run only specific categories (can specify multiple).",
)
@click.option(
    "--test-id",
    multiple=True,
    help="Run specific test IDs only (e.g., C1, C2). Can specify multiple.",
)
def run(model, temperature, category, test_id):
    """Run the benchmark against a model and collect responses."""
    # Load config
    config = Config()
    errors = config.validate()
    if errors:
        for error in errors:
            console.print(f"[red]✗ {error}[/red]")
        sys.exit(1)

    # Override config with CLI args
    if model:
        config.default_model = model
    if temperature is not None:
        config.default_temperature = temperature

    console.print("\n[bold cyan]═══ Consciousness Benchmark ═══[/bold cyan]\n")
    console.print(f"[bold]Model:[/bold] {config.default_model}")
    console.print(f"[bold]Temperature:[/bold] {config.default_temperature}")
    if category:
        console.print(f"[bold]Categories:[/bold] {', '.join(category)}")
    if test_id:
        console.print(f"[bold]Test IDs:[/bold] {', '.join(test_id)}")
    console.print()

    # Initialize components
    client = AnthropicClient(
        api_key=config.anthropic_api_key,
        model=config.default_model,
        temperature=config.default_temperature,
        max_tokens=config.default_max_tokens,
    )

    test_loader = TestLoader(config.test_cases_dir)
    test_runner = TestRunner(test_loader, client, config.results_dir)

    # Run tests
    results = test_runner.run_all_tests(
        categories=list(category) if category else None,
        test_ids=list(test_id) if test_id else None,
    )

    if results:
        console.print("[green]✓ Benchmark run complete![/green]")
        console.print(f"\nRun 'consciousness-benchmark evaluate' to score the responses.\n")


@main.command()
@click.argument("results_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--evaluator-model",
    default=None,
    help="Model to use for evaluation. Uses EVALUATOR_MODEL from .env if not specified.",
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    default=None,
    help="Output path for evaluation results. Auto-generated if not specified.",
)
def evaluate(results_file, evaluator_model, output):
    """Evaluate responses using AI (Claude) as evaluator."""
    # Load config
    config = Config()
    errors = config.validate()
    if errors:
        for error in errors:
            console.print(f"[red]✗ {error}[/red]")
        sys.exit(1)

    # Load results
    import json

    with open(results_file, "r") as f:
        results = json.load(f)

    # Setup evaluator client
    eval_model = evaluator_model or config.evaluator_model
    eval_client = AnthropicClient(
        api_key=config.anthropic_api_key,
        model=eval_model,
        temperature=config.evaluator_temperature,
    )

    console.print(f"\n[bold cyan]Evaluating with {eval_model}...[/bold cyan]")

    # Initialize evaluator
    scoring_guide_path = config.docs_dir / "AI-EVALUATOR-SCORING-GUIDE.md"
    evaluator = Evaluator(eval_client, scoring_guide_path)

    # Determine output path
    if not output:
        output = results_file.parent / f"{results_file.stem}_evaluated.json"

    # Evaluate
    evaluation = evaluator.evaluate_responses(results, output)

    # Print summary
    Reporter.print_summary(evaluation)

    # Save markdown report
    md_output = output.with_suffix(".md")
    Reporter.save_markdown_report(evaluation, md_output)


@main.command()
@click.argument("evaluation_file", type=click.Path(exists=True, path_type=Path))
def report(evaluation_file):
    """Display a summary report from evaluation results."""
    import json

    with open(evaluation_file, "r") as f:
        evaluation = json.load(f)

    Reporter.print_summary(evaluation)


@main.command()
def info():
    """Display benchmark information and configuration."""
    config = Config()

    console.print("\n[bold cyan]═══ Benchmark Configuration ═══[/bold cyan]\n")
    console.print(f"[bold]Default Model:[/bold] {config.default_model}")
    console.print(f"[bold]Default Temperature:[/bold] {config.default_temperature}")
    console.print(f"[bold]Evaluator Model:[/bold] {config.evaluator_model}")
    console.print(f"[bold]Test Cases Directory:[/bold] {config.test_cases_dir}")
    console.print(f"[bold]Results Directory:[/bold] {config.results_dir}")
    console.print(f"[bold]API Key Status:[/bold] {'✓ Set' if config.anthropic_api_key else '✗ Not Set'}\n")

    # Load and count tests
    test_loader = TestLoader(config.test_cases_dir)
    all_tests = test_loader.load_all_tests()

    console.print(f"[bold]Total Test Items:[/bold] {len(all_tests)}")

    # Count by category
    from collections import Counter

    categories = Counter(t.category for t in all_tests)
    for category, count in sorted(categories.items()):
        console.print(f"  - {category}: {count} items")

    console.print()


if __name__ == "__main__":
    main()
