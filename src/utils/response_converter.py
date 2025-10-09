def format_legal_answer(response):
    title_section = ""
    refs_section = ""
    if response.title:
        title_section = f"Title: {response.title.title} on {response.title.judgment_date}\n\n"
    answer_section = f"Comprehensive Answer:\n{response.answer}\n"
    if response.references:
        refs = "\n".join([f"- {r.title} on {r.judgment_date}" for r in response.references])
        refs_section = f"\nSimilar Cases References:\n{refs}"
    return f"{title_section}{answer_section}{refs_section}"
