from app.prompts import PAGE_CLEAN_PROMPT, ANSWER_PROMPT


def clean_page(text: str) -> str:
    return PAGE_CLEAN_PROMPT.format(text=text)


def build_answer_prompt(context: str, question: str, sources: list[str]) -> str:
    srs = ", ".join(sources)
    return ANSWER_PROMPT.format(context=context, question=question, sources=srs)
