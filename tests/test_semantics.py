"""What a screen reader is told about the dropdown."""

import pytest
from textual.app import App, ComposeResult
from textual.widgets import Input

from textual_autocomplete import AutoComplete
from textual_autocomplete._autocomplete import AutoCompleteList

if not hasattr(Input, "semantic_popup"):
    pytest.skip("this version of Textual can't describe widgets", allow_module_level=True)


class Fruit(App[None]):
    def compose(self) -> ComposeResult:
        field = Input(placeholder="Fruit")
        yield field
        yield AutoComplete(field, candidates=["Apple", "Apricot", "Banana"])


async def test_input_points_at_the_highlighted_option() -> None:
    app = Fruit()
    async with app.run_test() as pilot:

        def describe():
            return app._semantic_tree_builder.build(app.screen)

        field = describe().root.children[0]
        assert (field.role, field.expanded) == ("combobox", False)

        await pilot.press("a", "down")
        await pilot.pause()
        tree = describe()
        field, suggestions = tree.root.children
        assert tree.focus == field.key
        assert (field.value, field.expanded) == ("a", True)
        assert field.controls == [suggestions.key]
        assert suggestions.label == AutoCompleteList.semantic_label
        assert [option.label for option in suggestions.children] == [
            "Apple",
            "Apricot",
            "Banana",
        ]
        assert field.active_descendant == suggestions.children[1].key

        await pilot.press("escape")
        await pilot.pause()
        field = describe().root.children[0]
        assert field.expanded is False
        assert field.active_descendant is None
