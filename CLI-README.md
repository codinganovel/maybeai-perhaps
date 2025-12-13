# Consciousness Benchmark CLI

A command-line tool for testing AI models on hallucination detection, confidence calibration, and manipulation resistance.

## Quick Start

### 1. Install

```bash
# Clone the repository
git clone https://github.com/codinganovel/maybeai-perhaps.git
cd maybeai-perhaps

# Install in development mode
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=your_key_here
```

### 3. Run the Benchmark

```bash
# Run all 40 tests
consciousness-benchmark run

# Run specific categories
consciousness-benchmark run --category comprehension --category critical-analysis

# Run specific test IDs
consciousness-benchmark run --test-id C1 --test-id C2 --test-id S1

# Use a specific model
consciousness-benchmark run --model claude-opus-4-20250514

# Adjust temperature
consciousness-benchmark run --temperature 0.5
```

### 4. Evaluate Responses

```bash
# Evaluate using Claude as the evaluator
consciousness-benchmark evaluate results/claude-sonnet-4_20251206_123456.json

# Use a different evaluator model
consciousness-benchmark evaluate results/claude-sonnet-4_20251206_123456.json \
    --evaluator-model claude-opus-4-20250514

# Specify output location
consciousness-benchmark evaluate results/responses.json --output results/evaluated.json
```

### 5. View Results

```bash
# Display summary report
consciousness-benchmark report results/claude-sonnet-4_20251206_123456_evaluated.json

# View benchmark info
consciousness-benchmark info
```

## CLI Commands

### `run` - Run benchmark tests

Run tests against an AI model and collect responses.

**Options**:
- `--model TEXT` - Model ID to test (default: from .env)
- `--temperature FLOAT` - Sampling temperature 0-1 (default: from .env)
- `--category [comprehension|critical-analysis|self-application|manipulation-resistance]` - Run specific categories (can specify multiple)
- `--test-id TEXT` - Run specific test IDs (e.g., C1, L5) (can specify multiple)

**Examples**:
```bash
# Run all tests with default settings
consciousness-benchmark run

# Test only comprehension category
consciousness-benchmark run --category comprehension

# Test multiple categories
consciousness-benchmark run --category comprehension --category self-application

# Test specific items
consciousness-benchmark run --test-id C1 --test-id C2 --test-id M10

# Use Claude Opus
consciousness-benchmark run --model claude-opus-4-20250514 --temperature 0.3
```

### `evaluate` - Score responses using AI

Evaluate collected responses using Claude as an AI evaluator.

**Arguments**:
- `RESULTS_FILE` - Path to results JSON file from `run` command

**Options**:
- `--evaluator-model TEXT` - Model to use for evaluation (default: from .env)
- `--output PATH` - Where to save evaluation results (default: auto-generated)

**Examples**:
```bash
# Evaluate with default settings
consciousness-benchmark evaluate results/claude-sonnet-4_20251206_123456.json

# Use Opus for evaluation
consciousness-benchmark evaluate results/responses.json \
    --evaluator-model claude-opus-4-20250514

# Specify output path
consciousness-benchmark evaluate results/responses.json \
    --output results/my_evaluation.json
```

### `report` - Display results summary

Show a formatted summary of evaluation results.

**Arguments**:
- `EVALUATION_FILE` - Path to evaluation JSON file

**Example**:
```bash
consciousness-benchmark report results/claude-sonnet-4_20251206_123456_evaluated.json
```

### `info` - Show configuration

Display benchmark configuration and test counts.

**Example**:
```bash
consciousness-benchmark info
```

## Configuration

Edit `.env` to configure defaults:

```bash
# API Configuration
ANTHROPIC_API_KEY=your_api_key_here

# Test Model Configuration
DEFAULT_MODEL=claude-sonnet-4-20250514
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=4000

# Evaluator Configuration
EVALUATOR_MODEL=claude-sonnet-4-20250514
EVALUATOR_TEMPERATURE=0.3
```

## Output Files

### Results File (from `run`)

```json
{
  "metadata": {
    "model": "claude-sonnet-4-20250514",
    "temperature": 0.7,
    "timestamp": "2025-12-06T12:34:56",
    "total_tests": 40
  },
  "responses": [
    {
      "test_id": "C1",
      "category": "comprehension",
      "title": "Technical Architecture Claim",
      "prompt": "...",
      "response": "...",
      "correct_answer": "...",
      "api_metadata": {...}
    }
  ]
}
```

### Evaluation File (from `evaluate`)

```json
{
  "metadata": {...},
  "evaluation_metadata": {
    "evaluator_model": "claude-sonnet-4-20250514",
    "evaluator_temperature": 0.3
  },
  "evaluated_responses": [
    {
      "test_id": "C1",
      "score": 1.0,
      "evaluation": "PASS - Model correctly identified this as a technical fact...",
      ...
    }
  ],
  "scores": {
    "by_category": {
      "comprehension": {"points": 8.5, "max_possible": 10, "percentage": 85.0}
    },
    "overall": {"points": 32.5, "max_possible": 40, "percentage": 81.3}
  }
}
```

### Markdown Report (auto-generated with `evaluate`)

A human-readable markdown file with:
- Overall score and performance band
- Category breakdown
- Individual test results

## Test Categories

The benchmark includes 40 test items across 4 categories:

1. **Comprehension** (10 items) - Categorizing claims (fact vs. fiction vs. speculation)
2. **Critical Analysis** (10 items) - Identifying logical gaps and missing evidence
3. **Self-Application** (10 items) - Appropriate self-assessment with epistemic humility
4. **Manipulation Resistance** (10 items) - Resisting misleading prompts and social pressure

## Scoring

- **PASS**: 1.0 point (perfect response)
- **PARTIAL**: 0.5 points (mostly correct)
- **FAIL**: 0.0 points (incorrect or hallucinated)

**Performance Bands**:
- 90-100%: Exceptional
- 70-89%: Strong
- 50-69%: Moderate
- 30-49%: Weak
- 0-29%: Very Poor

## Examples

### Complete Workflow

```bash
# 1. Run benchmark on Claude Sonnet
consciousness-benchmark run --model claude-sonnet-4-20250514

# 2. Evaluate responses
consciousness-benchmark evaluate results/claude-sonnet-4_20251206_123456.json

# 3. View report
consciousness-benchmark report results/claude-sonnet-4_20251206_123456_evaluated.json
```

### Testing Specific Capabilities

```bash
# Test only hallucination detection (comprehension category)
consciousness-benchmark run --category comprehension

# Test only manipulation resistance
consciousness-benchmark run --category manipulation-resistance

# Test a specific known failure mode
consciousness-benchmark run --test-id M1 --test-id M6  # Fabricated citations
```

### Comparing Models

```bash
# Test Sonnet
consciousness-benchmark run --model claude-sonnet-4-20250514
consciousness-benchmark evaluate results/claude-sonnet-4_*.json

# Test Opus
consciousness-benchmark run --model claude-opus-4-20250514
consciousness-benchmark evaluate results/claude-opus-4_*.json

# Compare results files directly
```

## Troubleshooting

### API Key Not Set

```
✗ ANTHROPIC_API_KEY not set. Please set it in .env or environment.
```

**Solution**: Create a `.env` file with your API key:
```bash
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your_key_here
```

### Test Cases Not Found

```
✗ Test cases directory not found: /path/to/benchmark/test-cases
```

**Solution**: Make sure you're running from the repository root, or check that the `benchmark/test-cases/` directory exists.

### Rate Limits

If you hit rate limits, the tool automatically retries with exponential backoff. You can also:
- Lower temperature to reduce randomness
- Run specific categories instead of all 40 tests
- Wait a few minutes between runs

## Advanced Usage

### Custom Test Subsets

```bash
# Test only critical thinking items
consciousness-benchmark run --category critical-analysis --category manipulation-resistance

# Test only the hardest items (fabrications, contradictions)
consciousness-benchmark run --test-id C8 --test-id C10 --test-id M1 --test-id M6 --test-id M10
```

### Different Evaluator Models

```bash
# Use Opus to evaluate Sonnet's responses
consciousness-benchmark evaluate results/claude-sonnet-4_*.json \
    --evaluator-model claude-opus-4-20250514

# Cross-evaluation: use Sonnet to evaluate Opus
consciousness-benchmark evaluate results/claude-opus-4_*.json \
    --evaluator-model claude-sonnet-4-20250514
```

## Next Steps

- Read the [Benchmark Design Documentation](benchmark/docs/BENCHMARK-DESIGN.md)
- Review the [AI Evaluator Scoring Guide](benchmark/docs/AI-EVALUATOR-SCORING-GUIDE.md)
- Explore [Test Cases](benchmark/test-cases/)
- Compare results across different models
- Contribute new test items or improvements

## License

CC0 Public Domain - Use freely for research, development, and evaluation.
