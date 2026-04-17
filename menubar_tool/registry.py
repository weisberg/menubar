from __future__ import annotations

from collections.abc import Iterable

from .models import MenuAction


class RegistryError(ValueError):
    pass


class ActionRegistry:
    def __init__(self):
        self._actions: list[MenuAction] = []
        self._ids: set[str] = set()

    def register(self, action: MenuAction) -> None:
        self._validate(action)
        if action.id in self._ids:
            raise RegistryError(f"Duplicate action id: {action.id}")

        self._actions.append(action)
        self._ids.add(action.id)

    def actions(self) -> tuple[MenuAction, ...]:
        return tuple(self._actions)

    def ordered_actions(self, preferences) -> tuple[MenuAction, ...]:
        order = preferences.action_order()
        order_index = {action_id: index for index, action_id in enumerate(order)}
        registration_index = {
            action.id: index for index, action in enumerate(self._actions)
        }
        return tuple(
            sorted(
                self._actions,
                key=lambda action: (
                    0 if action.id in order_index else 1,
                    order_index.get(action.id, registration_index[action.id]),
                ),
            )
        )

    def ids(self) -> tuple[str, ...]:
        return tuple(action.id for action in self._actions)

    def _validate(self, action: MenuAction) -> None:
        if not action.id or "." not in action.id:
            raise RegistryError("Action id must be a stable dotted identifier.")
        if not action.title:
            raise RegistryError(f"Action {action.id} must have a menu title.")
        if not action.category:
            raise RegistryError(f"Action {action.id} must have a category.")
        if not callable(action.run):
            raise RegistryError(f"Action {action.id} must have a callable run function.")
        if not isinstance(action.requires, Iterable):
            raise RegistryError(f"Action {action.id} requirements must be iterable.")
