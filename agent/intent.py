from dataclasses import dataclass
from typing import Optional, List

@dataclass
class IntentHint:
    text_candidates: List[str]
    role: Optional[str] = None

class IntentLayer:
    """
    Given raw HTML.
    """
    def __init__(self, llm=None):
        self.llm = llm

    def find_button_locator(self, html: str, hints: IntentHint) -> str:
        # Heuristic first: prefer role+text; Playwright text engines are resilient.
        for t in hints.text_candidates:
            # Playwright supports :has-text() reliably
            candidate = f'button:has-text("{t}")'
            if t.lower() in html.lower():
                return candidate
        # Fallback to LLM (stub): return something like xpath/css that the LLM suggests
        return self._fallback_llm_locator(html, hints)

    def find_input_by_placeholder(self, html: str, placeholders: List[str]) -> str:
        for p in placeholders:
            if p.lower() in html.lower():
                return f'input[placeholder="{p}"], textarea[placeholder="{p}"]'
        return self._fallback_llm_input(html, placeholders)

    def _fallback_llm_locator(self, html, hints):
        # Plug the AI model here (OpenAI, Gemini). xpath/css same thing for now also 
        if hints.text_candidates:
            txt = hints.text_candidates[0]
            return f':is(button, a):has-text("{txt}")'
        return "button"

    def _fallback_llm_input(self, html, placeholders):
        if placeholders:
            return f':is(input, textarea)[placeholder="{placeholders[0]}"]'
        return "input"
    def _debug_llm_reasoning(self, prompt, response):
        print("=== LLM Prompt ===")
        print(prompt)
        print("=== LLM Response ===")
        print(response)
# (LLM that reasons on DOM)