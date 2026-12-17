"""
core/templates_data.py
Static library of reusable prompt templates, grouped by category.
"""

TEMPLATES = [
    {
        "title": "Code Review Request",
        "category": "Coding",
        "icon": "🐍",
        "prompt": (
            "Review the following {language} code for bugs, readability, and performance. "
            "List issues as bullet points and suggest specific fixes:\n\n```\n{code}\n```"
        ),
    },
    {
        "title": "Bug Explanation",
        "category": "Coding",
        "icon": "🐞",
        "prompt": (
            "I'm getting this error in {language}: \"{error_message}\". "
            "Explain the root cause and give a minimal fix with a short code example."
        ),
    },
    {
        "title": "Blog Post Draft",
        "category": "Writing",
        "icon": "✍️",
        "prompt": (
            "Write a {word_count}-word blog post about {topic} for {audience}. "
            "Use a {tone} tone, include an engaging introduction, 3 main sections with subheadings, "
            "and a short conclusion with a call to action."
        ),
    },
    {
        "title": "Professional Email",
        "category": "Business",
        "icon": "📧",
        "prompt": (
            "Write a professional email to {recipient} about {subject}. "
            "Keep it under {word_count} words, use a {tone} tone, and end with a clear next step."
        ),
    },
    {
        "title": "Meeting Summary",
        "category": "Business",
        "icon": "🗂️",
        "prompt": (
            "Summarize the following meeting notes into: 1) key decisions, 2) action items with owners, "
            "3) open questions. Notes:\n\n{notes}"
        ),
    },
    {
        "title": "Research Abstract",
        "category": "Academic",
        "icon": "📚",
        "prompt": (
            "Write a 150-200 word academic abstract for a paper about {topic}. "
            "Include: background, method, key finding, and implication. Use formal academic tone."
        ),
    },
    {
        "title": "Literature Comparison",
        "category": "Academic",
        "icon": "📖",
        "prompt": (
            "Compare and contrast the following two approaches to {topic}: {approach_a} vs {approach_b}. "
            "Present as a table with columns: Aspect, {approach_a}, {approach_b}."
        ),
    },
    {
        "title": "Data Analysis Plan",
        "category": "Data",
        "icon": "📊",
        "prompt": (
            "I have a dataset with columns: {columns}. Propose an analysis plan to answer: {question}. "
            "List the steps, statistical methods, and expected chart types."
        ),
    },
    {
        "title": "Short Story Prompt",
        "category": "Creative",
        "icon": "🎭",
        "prompt": (
            "Write a {word_count}-word short story in the {genre} genre, set in {setting}, "
            "featuring a protagonist who wants {goal}. Use vivid, sensory language."
        ),
    },
    {
        "title": "Product Pitch",
        "category": "Business",
        "icon": "🚀",
        "prompt": (
            "Write a 60-second elevator pitch for {product}, aimed at {audience}. "
            "Cover: the problem, the solution, why now, and a strong closing line."
        ),
    },
    {
        "title": "Interview Question Set",
        "category": "General",
        "icon": "🎤",
        "prompt": (
            "Generate 5 {difficulty} interview questions for a {role} position, "
            "covering both technical and behavioral aspects. Include a model answer for each."
        ),
    },
    {
        "title": "Study Guide",
        "category": "Academic",
        "icon": "🧠",
        "prompt": (
            "Create a study guide for {subject} covering: {topics}. "
            "Structure it as sections with key definitions, 3 practice questions per section, "
            "and a final summary."
        ),
    },
]


def get_categories() -> list[str]:
    return sorted({t["category"] for t in TEMPLATES})


def get_templates_by_category(category: str | None = None) -> list[dict]:
    if category is None or category == "All":
        return TEMPLATES
    return [t for t in TEMPLATES if t["category"] == category]
