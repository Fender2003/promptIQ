"""
LLM Service for Claude Haiku integration.
"""
import anthropic
from app.config import settings


class LLMService:
    """Service for interacting with Claude Haiku."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-5-haiku-20241022"

    def get_response(self, prompt: str) -> str:
        """Get a response from Claude Haiku."""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )
            return message.content[0].text
        except Exception as e:
            print(f"Error calling Claude: {e}")
            return "I'm sorry, I encountered an error processing your request."

    def extract_facts(self, user_prompt: str, ai_response: str) -> dict:
        """Extract structured facts from a prompt-response pair for evaluation."""
        facts_prompt = f"""
Analyze this AI collaboration interaction and extract facts. Return ONLY valid JSON with these boolean fields:

User prompt: {user_prompt}

AI response: {ai_response}

Evaluate and return JSON with these fields (all boolean/string):
- clear_task (boolean)
- goal_present (boolean)
- context_sufficient (boolean)
- ambiguity_present (boolean)
- expected_outcome_present (boolean)
- has_error_logs (boolean)
- code_present (boolean)
- clarification_requested (boolean)

Return only valid JSON, no other text.
"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": facts_prompt}
                ],
            )
            import json
            response_text = message.content[0].text.strip()
            # Try to extract JSON if it's wrapped in markdown
            if "```" in response_text:
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            facts = json.loads(response_text)
            return facts
        except Exception as e:
            print(f"Error extracting facts: {e}")
            return {
                "clear_task": False,
                "goal_present": False,
                "context_sufficient": False,
                "ambiguity_present": False,
                "expected_outcome_present": False,
                "has_error_logs": False,
                "code_present": False,
                "clarification_requested": False,
            }
