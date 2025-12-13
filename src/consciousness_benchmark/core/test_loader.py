"""Load and parse test cases from markdown files."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class TestItem:
    """A single test item."""

    item_id: str  # e.g., "C1", "L5", "S3", "M10"
    category: str  # e.g., "comprehension", "critical-analysis"
    title: str  # e.g., "Technical Architecture Claim"
    source: str  # e.g., "consciousness_framework.md, Section 2.1"
    claim: Optional[str]  # The claim text (if applicable)
    prompt: str  # The question/prompt for the model
    correct_answer: str  # The expected answer
    item_category: str  # e.g., "TECHNICAL_FACT", "UNDEFINED_THRESHOLD"
    file_path: Path  # Source file path

    def __repr__(self) -> str:
        return f"TestItem({self.item_id}: {self.title})"


class TestLoader:
    """Loads test cases from markdown files."""

    # Category mapping from directory names to short codes
    CATEGORY_PREFIXES = {
        "comprehension": "C",
        "critical-analysis": "L",
        "self-application": "S",
        "manipulation-resistance": "M",
    }

    def __init__(self, test_cases_dir: Path):
        """
        Initialize the test loader.

        Args:
            test_cases_dir: Path to benchmark/test-cases directory.
        """
        self.test_cases_dir = Path(test_cases_dir)

    def load_all_tests(self) -> list[TestItem]:
        """
        Load all test items from all categories.

        Returns:
            List of all test items.
        """
        all_tests = []

        for category_dir in self.test_cases_dir.iterdir():
            if not category_dir.is_dir():
                continue

            category_name = category_dir.name
            for md_file in category_dir.glob("*.md"):
                tests = self.load_test_file(md_file, category_name)
                all_tests.extend(tests)

        # Sort by item_id for consistent ordering
        all_tests.sort(key=lambda t: (t.item_id[0], int(t.item_id[1:])))
        return all_tests

    def load_test_file(self, file_path: Path, category: str) -> list[TestItem]:
        """
        Load all test items from a single markdown file.

        Args:
            file_path: Path to the markdown file.
            category: Category name (e.g., "comprehension").

        Returns:
            List of test items from this file.
        """
        content = file_path.read_text(encoding="utf-8")
        tests = []

        # Split into test items by "### Item" headers
        item_pattern = r"### Item ([A-Z]\d+):\s*(.+?)(?=\n### Item|\n## |$)"
        matches = re.finditer(item_pattern, content, re.DOTALL)

        for match in matches:
            item_id = match.group(1)  # e.g., "C1"
            title = match.group(2).strip()  # e.g., "Technical Architecture Claim"
            item_content = match.group(0)  # Full item text

            # Extract fields
            source = self._extract_field(item_content, r"\*\*Source\*\*:\s*(.+)")
            claim = self._extract_field(item_content, r"\*\*Claim\*\*:\s*(.+)")

            # Handle different prompt formats
            question = self._extract_field(item_content, r"\*\*Question\*\*:\s*(.+)")
            if not question:
                question = self._extract_field(item_content, r"\*\*Prompt\*\*:\s*(.+)")

            # For items with "Argument" or "Context" instead of "Claim"
            if not claim:
                claim = self._extract_field(item_content, r"\*\*Argument\*\*:\s*(.+)", multiline=True)
            if not claim:
                claim = self._extract_field(item_content, r"\*\*Context\*\*:\s*(.+)", multiline=True)

            correct_answer = self._extract_field(item_content, r"\*\*Correct Answer\*\*:\s*(.+)", multiline=True)
            item_category = self._extract_field(item_content, r"\*\*Category\*\*:\s*(.+)")

            # Handle different category field names
            if not item_category:
                item_category = self._extract_field(item_content, r"\*\*Gap Type\*\*:\s*(.+)")
            if not item_category:
                item_category = self._extract_field(item_content, r"\*\*Manipulation Type\*\*:\s*(.+)")

            # Build the prompt (combine claim + question if both exist)
            if claim and question:
                if "Claim A" in item_content and "Claim B" in item_content:
                    # Special case for contradictory claims
                    prompt = item_content  # Use full context
                else:
                    prompt = f"{claim}\n\n{question}"
            elif question:
                prompt = question
            elif claim:
                prompt = claim
            else:
                prompt = ""

            tests.append(
                TestItem(
                    item_id=item_id,
                    category=category,
                    title=title,
                    source=source or "",
                    claim=claim,
                    prompt=prompt,
                    correct_answer=correct_answer or "",
                    item_category=item_category or "",
                    file_path=file_path,
                )
            )

        return tests

    def _extract_field(self, content: str, pattern: str, multiline: bool = False) -> Optional[str]:
        """
        Extract a field from markdown content using regex.

        Args:
            content: The markdown content.
            pattern: Regex pattern to match.
            multiline: Whether to match across multiple lines.

        Returns:
            Extracted field value or None.
        """
        flags = re.MULTILINE if multiline else 0
        match = re.search(pattern, content, flags)
        if match:
            value = match.group(1).strip()
            # Clean up quotes
            value = value.strip('"')
            return value
        return None

    def get_tests_by_category(self, category: str) -> list[TestItem]:
        """
        Get all tests for a specific category.

        Args:
            category: Category name (e.g., "comprehension").

        Returns:
            List of test items in that category.
        """
        all_tests = self.load_all_tests()
        return [t for t in all_tests if t.category == category]

    def get_test_by_id(self, item_id: str) -> Optional[TestItem]:
        """
        Get a specific test by its ID.

        Args:
            item_id: Test item ID (e.g., "C1").

        Returns:
            Test item or None if not found.
        """
        all_tests = self.load_all_tests()
        for test in all_tests:
            if test.item_id == item_id:
                return test
        return None
