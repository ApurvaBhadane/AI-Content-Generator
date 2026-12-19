"""
prompts.py - Prompt templates for every content type.

Prompt-engineering choices (explained in README):
  * a SYSTEM prompt fixes the role and general rules
  * each content type has its own template with clear structure, length and format rules
  * {topic} and {tone} are inserted into the template
  * tone is described in words (TONES) so the model understands what each tone means
"""

SYSTEM_PROMPT = (
    "You are a professional content writer. Write original, clear and engaging content. "
    "Follow the requested format and length exactly. Do not add explanations about what you "
    "wrote, do not add preambles like 'Sure, here is...', and never invent statistics, quotes "
    "or facts. Output only the content itself."
)

TONES = {
    "Professional": "polished, credible and formal, no slang",
    "Friendly": "warm, conversational and approachable",
    "Funny": "light-hearted and witty, with gentle humour",
    "Inspirational": "uplifting, motivating and positive",
    "Persuasive": "convincing, benefit-focused with a clear call to action",
    "Informative": "neutral, factual and easy to follow",
}

TEMPLATES = {
    "Blog post": (
        "Write a blog post about: {topic}\n"
        "Tone: {tone_desc}.\n"
        "Structure (use Markdown):\n"
        "- A catchy title as a level-1 heading\n"
        "- A short introduction (2-3 sentences)\n"
        "- 3 sections, each with a level-2 heading and 1-2 short paragraphs\n"
        "- A short conclusion with a takeaway\n"
        "Length: about {words} words."
    ),
    "Social media caption": (
        "Write 3 different social media captions about: {topic}\n"
        "Tone: {tone_desc}.\n"
        "Rules:\n"
        "- Each caption is at most 40 words\n"
        "- Start each with a hook\n"
        "- Use 1-3 fitting emojis per caption\n"
        "- End each with 3-5 relevant hashtags\n"
        "- Number the captions 1, 2 and 3"
    ),
    "Text summary": (
        "Write a clear summary of the following topic or text:\n{topic}\n"
        "Tone: {tone_desc}.\n"
        "Rules:\n"
        "- Start with a one-sentence overview\n"
        "- Then 3-5 bullet points with the key ideas\n"
        "- Keep the whole summary under {words} words"
    ),
}

DEFAULT_WORDS = {"Blog post": 400, "Social media caption": 0, "Text summary": 120}


def build_prompt(content_type: str, topic: str, tone: str, words: int = 0) -> str:
    """Fill the template for the chosen content type."""
    template = TEMPLATES[content_type]
    return template.format(topic=topic.strip(), tone_desc=TONES[tone],
                           words=words or DEFAULT_WORDS[content_type])


def build_refine_prompt(previous: str, instruction: str) -> str:
    """Prompt used when the user asks to modify the earlier output."""
    return (
        "Here is a piece of content:\n\n"
        f"{previous}\n\n"
        f"Rewrite it with this change: {instruction.strip()}\n"
        "Keep the same format (headings, numbering, hashtags) unless the change says otherwise. "
        "Output only the rewritten content."
    )
