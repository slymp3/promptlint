"""
rules.py — each rule is a small function: (prompt_text) -> Finding | None.

Add a new rule by writing a function and adding it to ALL_RULES. That's
the entire extension model, on purpose.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

VAGUE_WORDS = {
    "something", "stuff", "things", "etc", "maybe", "kind of", "sort of",
    "whatever", "some kind", "basically", "just", "somehow",
}

FORMAT_HINTS = re.compile(
    r"\b(json|markdown|xml|table|bullet|numbered list|yaml|csv|format:|output:)\b", re.I
)

EXAMPLE_HINTS = re.compile(r"\b(for example|e\.g\.|example:|for instance)\b", re.I)

ROLE_HINTS = re.compile(r"\byou are\b|\bact as\b|\byour role\b", re.I)

STEP_HINTS = re.compile(r"\bstep by step\b|\bstep-by-step\b|\bfirst,.*then\b", re.I)


@dataclass
class Finding:
    rule: str
    severity: str   # "high" | "medium" | "low"
    message: str
    points: int      # deducted from the 100-point score


def rule_length(text: str) -> Finding | None:
    words = len(text.split())
    if words < 8:
        return Finding("length", "high",
                        f"Only {words} words — likely too little context for a reliable response.", 20)
    if words > 600:
        return Finding("length", "low",
                        f"{words} words — quite long; consider trimming or splitting into steps.", 5)
    return None


def rule_vague_language(text: str) -> Finding | None:
    lowered = text.lower()
    hits = [w for w in VAGUE_WORDS if w in lowered]
    if hits:
        sample = ", ".join(sorted(hits)[:5])
        return Finding("vague_language", "medium",
                        f"Vague filler words found ({sample}) — consider replacing with specifics.",
                        6 * min(len(hits), 3))
    return None


def rule_no_output_format(text: str) -> Finding | None:
    if not FORMAT_HINTS.search(text):
        return Finding("output_format", "medium",
                        "No output format specified (e.g. JSON, markdown, bullet list, table).", 12)
    return None


def rule_no_examples_on_long_prompt(text: str) -> Finding | None:
    words = len(text.split())
    if words > 60 and not EXAMPLE_HINTS.search(text):
        return Finding("examples", "low",
                        "Prompt is detailed but has no example — examples usually improve consistency.", 8)
    return None


def rule_no_role_or_persona(text: str) -> Finding | None:
    if not ROLE_HINTS.search(text):
        return Finding("role", "low",
                        "No role/persona set (e.g. 'You are a ...') — often improves tone consistency.", 5)
    return None


def rule_multiple_questions(text: str) -> Finding | None:
    q_count = text.count("?")
    if q_count >= 3:
        return Finding("multiple_questions", "medium",
                        f"{q_count} question marks — multiple asks in one prompt increase ambiguity risk.", 8)
    return None


def rule_no_step_guidance_on_complex_task(text: str) -> Finding | None:
    words = len(text.split())
    complex_signal = bool(re.search(r"\band\b.*\band\b.*\band\b", text, re.I))
    if words > 80 and complex_signal and not STEP_HINTS.search(text):
        return Finding("step_guidance", "low",
                        "Multi-part task with no step-by-step guidance requested — consider asking for "
                        "reasoning steps for more reliable results.", 6)
    return None


ALL_RULES = [
    rule_length,
    rule_vague_language,
    rule_no_output_format,
    rule_no_examples_on_long_prompt,
    rule_no_role_or_persona,
    rule_multiple_questions,
    rule_no_step_guidance_on_complex_task,
]
