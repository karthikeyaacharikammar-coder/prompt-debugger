
"""
PromptLab AI
Rule-based Prompt Quality Analyzer
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


VAGUE_WORDS = {
    "something", "stuff", "things", "somehow", "etc",
    "various", "maybe", "somewhat", "kind of",
}

INSTRUCTION_VERBS = {
    "write", "create", "generate", "explain", "summarize",
    "translate", "analyze", "list", "design", "build",
    "compare", "describe", "draft", "review", "fix",
    "optimize", "improve", "convert", "outline", "plan",
    "teach", "calculate", "identify", "recommend",
}

OUTPUT_FORMAT_HINTS = {
    "format", "json", "table", "bullet", "list", "markdown",
    "word count", "words", "sentences", "code", "csv",
    "steps", "sections", "paragraph", "headings",
    "numbered", "example",
}

CONSTRAINT_HINTS = {
    "must", "should", "avoid", "do not", "don't", "only",
    "limit", "within", "no more than", "at least",
    "exactly", "tone", "audience", "language",
    "under", "maximum", "minimum",
}

CONTEXT_HINTS = {
    "audience", "background", "context", "purpose",
    "goal", "objective", "beginner", "student",
    "professional", "customer", "developer",
    "for whom", "intended for", "target audience",
}

CATEGORY_KEYWORDS = {
    "Coding": {
        "code", "function", "python", "javascript", "bug",
        "api", "sql", "algorithm", "script", "debug",
    },
    "Writing": {
        "essay", "blog", "article", "story", "poem",
        "write", "paragraph", "letter",
    },
    "Business": {
        "email", "report", "proposal", "meeting",
        "strategy", "marketing", "sales", "pitch",
    },
    "Academic": {
        "research", "thesis", "study", "paper",
        "citation", "literature", "assignment",
    },
    "Data": {
        "data", "dataset", "chart", "graph",
        "statistics", "csv", "analyze",
    },
    "Creative": {
        "creative", "fiction", "character", "plot", "art",
    },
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


def _contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
    return bool(re.search(pattern, text, re.IGNORECASE))


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text))


def _score_clarity(text: str) -> tuple[float, list[str]]:
    issues = []
    words = re.findall(r"\b[\w']+\b", text.lower())

    vague_hits = [word for word in words if word in VAGUE_WORDS]
    has_instruction = any(
        _contains_phrase(text, verb) for verb in INSTRUCTION_VERBS
    )

    score = 100.0

    if vague_hits:
        score -= min(40, len(vague_hits) * 10)
        issues.append(
            f"Contains {len(vague_hits)} vague word(s)."
        )

    if not has_instruction:
        score -= 25
        issues.append(
            "No clear action or instruction was detected."
        )

    if len(words) < 3:
        score -= 25
        issues.append(
            "Prompt is very short and lacks useful details."
        )

    return max(0.0, score), issues


def _score_specificity(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 35.0

    has_format = any(
        _contains_phrase(text, hint)
        for hint in OUTPUT_FORMAT_HINTS
    )

    has_numbers = bool(re.search(r"\d+", text))
    has_examples = _contains_phrase(text, "example")

    if has_format:
        score += 30
    else:
        issues.append(
            "No specific output format or structure was requested."
        )

    if has_numbers:
        score += 15

    if has_examples:
        score += 10

    if _contains_phrase(text, "include"):
        score += 10

    return min(100.0, score), issues


def _score_context(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 30.0

    context_hits = sum(
        1 for hint in CONTEXT_HINTS
        if _contains_phrase(text, hint)
    )

    has_role = bool(
        re.search(r"\bact as\b|\byou are\b|\brole\b", text, re.I)
    )

    has_audience = bool(
        re.search(
            r"\bfor a\b|\bfor an\b|\bfor the\b|\baudience\b",
            text,
            re.I,
        )
    )

    if context_hits:
        score += min(40, context_hits * 15)

    if has_role:
        score += 15

    if has_audience:
        score += 15

    if score < 60:
        issues.append(
            "Add background information, a role, or the intended audience."
        )

    return min(100.0, score), issues


def _score_structure(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 60.0

    has_bullets = bool(
        re.search(r"(?m)^\s*[-*•]\s+", text)
    )

    has_numbered_steps = bool(
        re.search(r"(?m)^\s*\d+[.)]\s+", text)
    )

    has_headings = bool(
        re.search(r"(?m)^\s*#{1,6}\s+", text)
    )

    if has_bullets or has_numbered_steps:
        score += 20

    if has_headings:
        score += 10

    if len(text.splitlines()) > 2:
        score += 10

    if text.strip() and text.strip()[0].islower():
        score -= 5

    if score < 70:
        issues.append(
            "Use headings, numbered steps, or bullet points "
            "to organize complex instructions."
        )

    return max(0.0, min(100.0, score)), issues


def _score_ambiguity(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 100.0

    lower = text.lower()

    ambiguous_phrases = [
        "or something",
        "whatever you think",
        "in some way",
        "make it better",
        "do the needful",
        "as appropriate",
    ]

    hits = sum(
        1 for phrase in ambiguous_phrases
        if phrase in lower
    )

    if hits:
        score -= min(50, hits * 20)
        issues.append(
            "Some instructions are open-ended or ambiguous."
        )

    return max(0.0, score), issues


def _score_completeness(text: str) -> tuple[float, list[str]]:
    issues = []
    score = 25.0

    has_instruction = any(
        _contains_phrase(text, verb)
        for verb in INSTRUCTION_VERBS
    )

    has_format = any(
        _contains_phrase(text, hint)
        for hint in OUTPUT_FORMAT_HINTS
    )

    has_constraint = any(
        _contains_phrase(text, hint)
        for hint in CONSTRAINT_HINTS
    )

    has_context = any(
        _contains_phrase(text, hint)
        for hint in CONTEXT_HINTS
    )

    if has_instruction:
        score += 25

    if has_format:
        score += 20

    if has_constraint:
        score += 15
    else:
        issues.append(
            "Add constraints such as tone, length, or language."
        )

    if has_context:
        score += 15

    return min(100.0, score), issues


def _detect_tone(text: str) -> str:
    lower = text.lower()

    if any(word in lower for word in ["please", "kindly"]):
        return "Polite"

    if any(
        word in lower
        for word in ["urgent", "asap", "immediately"]
    ):
        return "Urgent"

    if any(
        word in lower
        for word in ["formal", "professional", "official"]
    ):
        return "Formal"

    return "Neutral"


def _detect_category(text: str) -> str:
    lower = text.lower()

    best_category = "General"
    best_hits = 0

    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(
            1 for keyword in keywords
            if _contains_phrase(lower, keyword)
        )

        if hits > best_hits:
            best_category = category
            best_hits = hits

    return best_category


def analyze_prompt(text: str) -> AnalysisResult:
    """Analyze a prompt and return quality scores and suggestions."""

    text = (text or "").strip()

    if not text:
        return AnalysisResult(
            overall_score=0.0,
            clarity=0.0,
            specificity=0.0,
            context=0.0,
            structure=0.0,
            ambiguity=0.0,
            completeness=0.0,
            tone="Unknown",
            length_words=0,
            category="General",
            issues=["Prompt cannot be empty."],
            suggestions=["Enter a prompt before clicking Analyze."],
        )

    clarity, clarity_issues = _score_clarity(text)
    specificity, spec_issues = _score_specificity(text)
    context, context_issues = _score_context(text)
    structure, structure_issues = _score_structure(text)
    ambiguity, ambiguity_issues = _score_ambiguity(text)
    completeness, completeness_issues = _score_completeness(text)

    overall = round(
        clarity * 0.20
        + specificity * 0.20
        + context * 0.15
        + structure * 0.10
        + ambiguity * 0.15
        + completeness * 0.20,
        1,
    )

    issues = (
        clarity_issues
        + spec_issues
        + context_issues
        + structure_issues
        + ambiguity_issues
        + completeness_issues
    )

    suggestions = []

    if clarity < 70:
        suggestions.append(
            "Start with a clear action verb and use precise language."
        )

    if specificity < 70:
        suggestions.append(
            "Specify the required output format, length, and details."
        )

    if context < 70:
        suggestions.append(
            "Add the AI's role, background, and intended audience."
        )

    if structure < 70:
        suggestions.append(
            "Organize complex instructions using headings or numbered steps."
        )

    if ambiguity < 70:
        suggestions.append(
            "Replace unclear instructions with specific requirements."
        )

    if completeness < 70:
        suggestions.append(
            "Add constraints such as tone, language, and things to avoid."
        )

    if not suggestions:
        suggestions.append(
            "Your prompt is well structured. Consider adding a "
            "sample input and expected output for greater precision."
        )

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
