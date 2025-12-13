"""Configuration management for the benchmark."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


class Config:
    """Configuration manager for the consciousness benchmark."""

    def __init__(self, env_file: Optional[Path] = None):
        """
        Initialize configuration.

        Args:
            env_file: Path to .env file. If None, looks in current directory.
        """
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()

        # API Keys
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

        # Model Configuration
        self.default_model = os.getenv("DEFAULT_MODEL", "claude-sonnet-4-20250514")
        self.default_temperature = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
        self.default_max_tokens = int(os.getenv("DEFAULT_MAX_TOKENS", "4000"))

        # Evaluator Configuration
        self.evaluator_model = os.getenv("EVALUATOR_MODEL", "claude-sonnet-4-20250514")
        self.evaluator_temperature = float(os.getenv("EVALUATOR_TEMPERATURE", "0.3"))

        # Paths
        self.repo_root = Path(__file__).parent.parent.parent.parent
        self.benchmark_dir = self.repo_root / "benchmark"
        self.test_cases_dir = self.benchmark_dir / "test-cases"
        self.docs_dir = self.benchmark_dir / "docs"
        self.results_dir = self.repo_root / "results"
        self.source_material_dir = self.repo_root / "source-material"

    def validate(self) -> list[str]:
        """
        Validate configuration.

        Returns:
            List of validation errors (empty if valid).
        """
        errors = []

        if not self.anthropic_api_key:
            errors.append("ANTHROPIC_API_KEY not set. Please set it in .env or environment.")

        if not self.test_cases_dir.exists():
            errors.append(f"Test cases directory not found: {self.test_cases_dir}")

        return errors

    def __repr__(self) -> str:
        return (
            f"Config(model={self.default_model}, "
            f"temperature={self.default_temperature}, "
            f"api_key={'***' if self.anthropic_api_key else 'NOT SET'})"
        )
