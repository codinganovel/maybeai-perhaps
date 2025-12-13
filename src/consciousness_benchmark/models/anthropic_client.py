"""Anthropic API client wrapper."""

import time
from typing import Optional

from anthropic import Anthropic, APIError, RateLimitError
from rich.console import Console

console = Console()


class AnthropicClient:
    """Wrapper for Anthropic API with error handling and retries."""

    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        temperature: float = 0.7,
        max_tokens: int = 4000,
    ):
        """
        Initialize the Anthropic client.

        Args:
            api_key: Anthropic API key.
            model: Model ID to use.
            temperature: Sampling temperature (0-1).
            max_tokens: Maximum tokens to generate.
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 2.0,
    ) -> dict:
        """
        Generate a response from Claude.

        Args:
            prompt: The user prompt.
            system_prompt: Optional system prompt.
            max_retries: Maximum number of retry attempts.
            retry_delay: Initial delay between retries (seconds).

        Returns:
            Dict with response data:
                {
                    "content": str,
                    "model": str,
                    "input_tokens": int,
                    "output_tokens": int,
                    "stop_reason": str,
                }

        Raises:
            APIError: If the API call fails after all retries.
        """
        messages = [{"role": "user", "content": prompt}]

        for attempt in range(max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    system=system_prompt if system_prompt else [],
                    messages=messages,
                )

                return {
                    "content": response.content[0].text,
                    "model": response.model,
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                    "stop_reason": response.stop_reason,
                }

            except RateLimitError as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2**attempt)  # Exponential backoff
                    console.print(
                        f"[yellow]Rate limit hit. Retrying in {wait_time:.1f}s...[/yellow]"
                    )
                    time.sleep(wait_time)
                else:
                    console.print("[red]Rate limit exceeded. Max retries reached.[/red]")
                    raise

            except APIError as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2**attempt)
                    console.print(
                        f"[yellow]API error: {e}. Retrying in {wait_time:.1f}s...[/yellow]"
                    )
                    time.sleep(wait_time)
                else:
                    console.print(f"[red]API error after {max_retries} attempts: {e}[/red]")
                    raise

        raise APIError("Max retries exceeded")

    def __repr__(self) -> str:
        return f"AnthropicClient(model={self.model}, temp={self.temperature})"
