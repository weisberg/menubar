from menubar_tool.decorators import menubar_action


@menubar_action(
    id="local.sample.bracket_text",
    title="Bracket Text",
    category="Local Samples",
)
def bracket_text(text: str) -> str:
    return f"[{text}]"


@menubar_action(
    id="local.sample.count_characters",
    title="Count Characters",
    category="Local Samples",
)
def count_characters(text: str) -> str:
    return f"{len(text)} characters"
