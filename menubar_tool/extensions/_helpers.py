from __future__ import annotations

from collections.abc import Callable

from ..models import ActionContext, ActionResult, MenuAction


def text_transform_action(
    *,
    action_id: str,
    title: str,
    category: str,
    transform: Callable[[str], str],
    success_message: str,
    empty_message: str = "The clipboard does not contain text.",
) -> MenuAction:
    def run(context: ActionContext) -> ActionResult:
        text = context.clipboard.read_text()
        if text is None or text == "":
            return ActionResult.failure("No Text Found", empty_message)

        try:
            output = transform(text)
        except ValueError as exc:
            return ActionResult.failure("Action Failed", str(exc))

        if output == "":
            return ActionResult.failure(
                "Nothing To Copy",
                "The action produced empty text.",
            )

        context.clipboard.write_text(output)
        return ActionResult.success("Clipboard Updated", success_message)

    return MenuAction(
        id=action_id,
        title=title,
        category=category,
        requires=("text",),
        run=run,
    )
