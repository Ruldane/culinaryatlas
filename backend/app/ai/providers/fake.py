"""A model for the tests: no network, no cost, always the same answers."""

from typing import Any

from pydantic import BaseModel

from app.ai.providers.base import Reply, Task, Usage
from app.modules.catalog.foods import FoodGroup, read_foods


class FakeModel:
    """Reads the data with simple rules. It never judges the quality of real answers."""

    name = "fake"

    def answer[Output: BaseModel](
        self, task: Task[Output], data: dict[str, Any], seconds: float, image: bytes | None = None
    ) -> Reply[Output]:
        """Build an answer that depends only on the data."""
        del seconds, image
        values = getattr(self, f"_{task.name}")(data)
        sources = frozenset(one["source"] for one in values["prices"]) if task.web else frozenset()
        usage = Usage(self.name, input_tokens=100, output_tokens=50)
        return Reply(task.output.model_validate(values), usage, sources)

    def _understand(self, data: dict[str, Any]) -> dict[str, Any]:
        request = data["request"].lower()
        left_out = [group for group in FoodGroup if f"without {group}" in request]
        start, found, listed = request.partition("i have ")
        items = listed.split(".")[0].replace(" and ", ",").split(",") if found else []
        return {
            "intent": "create" if "invent" in request else "find",
            "search": start if found and start.strip() else data["request"],
            "ingredients": [item.strip() for item in items if read_foods(item).known],
            "leave_out_groups": left_out,
            "leave_out_foods": [],
            "max_minutes": 30 if "quick" in request else None,
            "servings": None,
            "question_back": "What are you allergic to?" if "allergic?" in request else None,
        }

    def _answer(self, data: dict[str, Any]) -> dict[str, Any]:
        recipes = data["recipes"][:3]
        return {
            "message": f"{recipes[0]['title']} is the closest to what you asked.",
            "recipes": [
                {"id": recipe["id"], "why": f"It has {recipe['ingredients'][0]}."}
                for recipe in recipes
            ],
            "enough": True,
        }

    def _create(self, data: dict[str, Any]) -> dict[str, Any]:
        foods = data["ingredients"] or ["potato"]
        return self._recipe(f"Pan of {foods[0]}", foods, data["servings"] or 2)

    def _adapt(self, data: dict[str, Any]) -> dict[str, Any]:
        written = self._recipe(
            f"{data['recipe']['title']}, adapted", ["rice", "carrot"], data["servings"] or 2
        )
        return written | {"changes": ["Rice replaces the main ingredient, for the same bite."]}

    def _see(self, _: dict[str, Any]) -> dict[str, Any]:
        return {
            "foods": [
                {"name": "egg", "quantity": 6, "unit": None, "sure": True},
                {"name": "potato", "quantity": None, "unit": None, "sure": True},
                {"name": "cream", "quantity": None, "unit": None, "sure": False},
            ]
        }

    def _read_receipt(self, _: dict[str, Any]) -> dict[str, Any]:
        line = {"packs": 1, "quantity": 1, "unit": "kg", "loose": False, "sure": True}
        return {
            "shop": "Corner Market",
            "day": None,
            "currency": "EUR",
            "foods": [
                line | {"name": "aubergine", "product": "AUBERGINES", "price": 3.2},
                line | {"name": "tomato", "product": "TOMATES GRAPPE", "price": 2.5},
            ],
        }

    def _read_card(self, _: dict[str, Any]) -> dict[str, Any]:
        return self._kept("Grandma's potato cake", "Pommes de terre, 1 kg. Beurre.")

    def _listen(self, data: dict[str, Any]) -> dict[str, Any]:
        return self._kept(data["story"].split(".")[0][:120], "")

    def _kept(self, title: str, original: str) -> dict[str, Any]:
        return {
            "title": title,
            "description": "",
            "servings": None,
            "prep_minutes": None,
            "cook_minutes": 40,
            "total_minutes": None,
            "ingredients": [
                {"quantity": "1", "unit": "kg", "name": "potatoes", "note": ""},
                {"quantity": "", "unit": None, "name": "butter", "note": "the size of a walnut"},
            ],
            "steps": [{"instruction": "Bake until golden.", "minutes": 40}],
            "doubts": ["The heat of the oven is not written."],
            "original": original,
        }

    def _estimate(self, _: dict[str, Any]) -> dict[str, Any]:
        return {
            "servings": 4,
            "prep_minutes": 15,
            "cook_minutes": 30,
            "total_minutes": 45,
            "difficulty": "easy",
            "course": "main",
        }

    def _remember(self, data: dict[str, Any]) -> dict[str, Any]:
        first = data["recipes"][0] if data["recipes"] else None
        sure = bool(data["clues"])
        return {
            "message": "I think I know this dish." if sure else "I have a first lead.",
            "questions": [] if sure or data["last_round"] else ["Was it eaten hot or cold?"],
            "guesses": [
                {
                    "name": first["title"] if first else "Stew of the house",
                    "country": None,
                    "why": "It has what you remember.",
                    "confidence": "strong" if sure else "possible",
                    "recipe": first["id"] if first else None,
                }
            ],
        }

    def _rescue(self, data: dict[str, Any]) -> dict[str, Any]:
        return {
            "throw_away": False,
            "message": f"It can be saved: {data['problem']}",
            "now": ["Take the pan off the heat.", "Add a peeled potato and wait ten minutes."],
            "next_time": "Season at the end, and taste first.",
        }

    def _find_prices(self, data: dict[str, Any]) -> dict[str, Any]:
        # The last food stays without a price, as it happens in a real search.
        foods = [food["food"] for food in data["foods"]]
        return {
            "prices": [
                {
                    "food": food,
                    "product": f"{food}, one kilo",
                    "price": 2.5,
                    "currency": data["currency"],
                    "quantity": 1,
                    "unit": "kg",
                    "loose": False,
                    "basis": "shop",
                    "source": f"https://shop.example/{number}",
                }
                for number, food in enumerate(foods[:-1] or foods)
            ]
        }

    def _translate(self, data: dict[str, Any]) -> dict[str, Any]:
        def mark(text: str) -> str:
            return f"{data['language']}: {text}" if text else ""

        return {
            "title": mark(data["title"]),
            "description": mark(data["description"]),
            "ingredients": [
                {name: mark(text) for name, text in line.items()} for line in data["ingredients"]
            ],
            "steps": [mark(step) for step in data["steps"]],
        }

    def _recipe(self, title: str, foods: list[str], servings: int) -> dict[str, Any]:
        return {
            "message": "Taste it before you serve it.",
            "title": title[:120],
            "description": "A short pan dish for a weeknight.",
            "servings": servings,
            "prep_minutes": 10,
            "cook_minutes": 15,
            "total_minutes": 25,
            "difficulty": "easy",
            "ingredients": [
                {"quantity": "200", "unit": "g", "name": food, "note": ""} for food in foods
            ],
            "steps": [
                {"instruction": f"Cut the {' and the '.join(foods)}.", "minutes": None},
                {"instruction": "Cook in a hot pan until tender.", "minutes": 15},
            ],
            "leaves_out_groups": [],
            "leaves_out_foods": [],
            "changes": [],
        }
