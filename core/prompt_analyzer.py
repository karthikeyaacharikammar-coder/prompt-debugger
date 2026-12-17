"""
core/prompt_analyzer.py
Rule-based prompt quality analysis (no external ML dependency required).

Produces a structured `AnalysisResult` covering clarity, specificity,
context, structure, ambiguity, completeness, tone, and length, plus an
overall 0-100 quality score, detected issues, and suggestions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

VAGUE_WORDS = {
    "something", "stuff", "things", "good", "nice", "better", "asap",
    "quickly", "somehow", "etc", "various", "some", "maybe", "kind of",
}

INSTRUCTION_VERBS = {
    "write", "create", "generate", "explain", "summarize", "translate",
    "analyze", "list", "design", "build", "compare", "describe", "draft",
    "review", "fix", "optimize", "improve", "convert", "outline", "plan",
}

OUTPUT_FORMAT_HINTS = {
    "format", "json", "table", "bullet", "list", "markdown", "paragraph",
    "word count", "words", "sentences", "code", "csv", "steps", "sections",
}

CONSTRAINT_HINTS = {
    "must", "should", "avoid", "do not", "don't", "only", "limit", "within",
    "no more than", "at least", "exactly", "tone", "audience", "language",
}

CATEGORY_KEYWORDS = {
    "Coding": {"code", "function", "python", "javascript", "bug", "api", "sql", "algorithm", "script", "debug"},
    "Writing": {"essay", "blog", "article", "story", "poem", "write", "paragraph", "letter"},
    "Business": {"email", "report", "proposal", "meeting", "strategy", "marketing", "sales", "pitch"},
    "Academic": {"research", "thesis", "study", "paper", "citation", "analysis", "literature"},
    "Data": {"data", "dataset", "chart", "graph", "statistics", "csv", "analyze"},
    "Creative": {"story", "poem", "creative", "fiction", "character", "plot", "art"},
    "General": set(),
}


@dataclass
class AnalysisResult:
    overall_score: float
    clarity: float
    specificity: float
    context: float
    structure: float
    ambiguity: float
    completeness: float
    tone: str
    length_words: int
    category: str
    issues: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "overall_score": self.overall_score,
            "clarity": self.clarity,
            "specificity": self.specificity,
            "context": self.context,
            "structure": self.structure,
            "ambiguity": self.ambiguity,
            "completeness": self.completeness,
            "tone": self.tone,
            "length_words": self.length_words,
            "category": self.category,
            "issues": self.issues,
            "suggestions": self.suggestions,
        }


def _word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def _score_clarity(text: str, words: list[str]) -> tuple[float, list[str]]:
    issues = []
    vague_hits = sum(1 for w in words if w in VAGUE_WORDS)
    score = 100.0
    if vague_hits:
        score -= min(40, vague_hits * 10)
        issues.append(f"Contains {vague_hits} vague term(s) (e.g. 'stuff', 'good', 'quickly').")
    if len(text.strip()) < 10:
        score -= 30
        issues.append("Prompt is extremely short, leaving little for the model to work with.")
    if not any(v in words for v in INSTRUCTION_VERBS):
        score -= 20
        issues.append("No clear instruction verb detected (e.g. 'write', 'explain', 'create').")
    return max(0.0, score), issues


def _score_specificity(text: str, words: list[str]) -> tuple[float, list[str]]:
    issues = []
    score = 50.0
    if any(h in text.lower() for h in OUTPUT_FORMAT_HINTS):
        score += 25
    else:
        issues.append("No output format specified (length, structure, or format).")
    if re.search(r"\d", text):
        score += 15
    if len(words) > 15:
        score += 10
    return min(100.0, score), issues


def _score_context(text: str) -> tuple[float, list[str]]:
    issues = []
    lower = text.lower()
    score = 40.0
    context_markers = ["for", "audience", "who", "purpose", "goal", "context", "because", "so that"]
    hits = sum(1 for m in context_markers if m in lower)
    score += min(60, hits * 15)
    if hits == 0:
        issues.append("No background context or purpose given (who it's for / why).")
    return min(100.0, score), issues


def _score_structure(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 60.0
    if any(marker in text for marker in ["\n-", "\n*", "1.", "2."]):
        score += 20
    if len(text.split(".")) > 3:
        score += 10
    if len(text.strip()) > 0 and text.strip()[0].islower():
        score -= 10
        issues.append("Prompt doesn't start with a capital letter.")
    return max(0.0, min(100.0, score)), issues


def _score_ambiguity(text: str, words: list[str]) -> tuple[float, list[str]]:
    """Higher = less ambiguous (clearer)."""
    issues = []
    score = 100.0
    ambiguous_markers = ["it", "this", "that", "thing", "maybe", "possibly", "or something"]
    hits = sum(words.count(m) for m in ambiguous_markers)
    score -= min(50, hits * 12)
    if "?" in text and len(text) < 40:
        score -= 15
        issues.append("Prompt reads as an open-ended question without enough constraints.")
    if hits >= 2:
        issues.append("Multiple ambiguous references (e.g. 'it', 'this') without clear antecedents.")
    return max(0.0, score), issues


def _score_completeness(text: str) -> tuple[float, list[str]]:
    issues = []
    lower = text.lower()
    score = 30.0
    if any(v in lower for v in INSTRUCTION_VERBS):
        score += 25
    if any(h in lower for h in OUTPUT_FORMAT_HINTS):
        score += 20
    if any(h in lower for h in CONSTRAINT_HINTS):
        score += 25
    else:
        issues.append("No explicit constraints given (tone, audience, length, or things to avoid).")
    return min(100.0, score), issues


def _detect_tone(text: str) -> str:
    lower = text.lower()
    if any(w in lower for w in ["please", "kindly", "would you"]):
        return "Polite"
    if any(w in lower for w in ["urgent", "asap", "immediately", "now"]):
        return "Urgent"
    if text.isupper():
        return "Assertive"
    if any(w in lower for w in ["formal", "professional", "official"]):
        return "Formal"
    return "Neutral"


def _detect_category(text: str) -> str:
    lower = text.lower()
    best_cat, best_hits = "General", 0
    for cat, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(1 for k in keywords if k in lower)
        if hits > best_hits:
            best_cat, best_hits = cat, hits
    return best_cat


def analyze_prompt(text: str) -> AnalysisResult:
    """Run the full rule-based analysis pipeline on a prompt string."""
    text = text or ""
    words = [w.lower() for w in re.findall(r"\b[\w']+\b", text)]

    clarity, clarity_issues = _score_clarity(text, words)
    specificity, spec_issues = _score_specificity(text, words)
    context, ctx_issues = _score_context(text)
    structure, struct_issues = _score_structure(text)
    ambiguity, amb_issues = _score_ambiguity(text, words)
    completeness, comp_issues = _score_completeness(text)

    overall = round(
        clarity * 0.20
        + specificity * 0.20
        + context * 0.15
        + structure * 0.10
        + ambiguity * 0.15
        + completeness * 0.20,
        1,
    )

    issues = clarity_issues + spec_issues + ctx_issues + struct_issues + amb_issues + comp_issues

    suggestions = []
    if clarity < 70:
        suggestions.append("Use a clear instruction verb and avoid vague words like 'stuff' or 'good'.")
    if specificity < 70:
        suggestions.append("Specify the desired output format, length, or structure explicitly.")
    if context < 70:
        suggestions.append("Add context: who is this for, and what's the end goal?")
    if structure < 70:
        suggestions.append("Break multi-part requests into numbered steps or bullet points.")
    if ambiguity < 70:
        suggestions.append("Replace ambiguous references ('it', 'this') with concrete nouns.")
    if completeness < 70:
        suggestions.append("Add constraints such as tone, audience, or things to avoid.")
    if not suggestions:
        suggestions.append("This prompt is solid — consider adding an example to push it further.")

    return AnalysisResult(
        overall_score=overall,
        clarity=round(clarity, 1),
        specificity=round(specificity, 1),
        context=round(context, 1),
        structure=round(structure, 1),
        ambiguity=round(ambiguity, 1),
        completeness=round(completeness, 1),
        tone=_detect_tone(text),
        length_words=_word_count(text),
        category=_detect_category(text),
        issues=issues,
        suggestions=suggestions,
    )
