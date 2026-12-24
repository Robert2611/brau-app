"""A recipe that becomes a batch. The fields are those of the batch and its rows,
except that a malt, hop or yeast can also be given by its name."""

from typing import Annotated, Literal

from pydantic import StringConstraints

from ..brews.models import Celsius, Change, Grams, HopRow, Kilograms, Liters, Minutes, Name, Notes, Reference

Variety = Reference | Name  # an id, or the name of one that is created if it doesn't exist
Text = Annotated[str, StringConstraints(max_length=20_000)]


class RecipeMalt(Change):
    malt: Variety | None = None
    amount_kg: Kilograms | None = None


class RecipeHop(HopRow):
    hop_id: None = None  # `hop` instead
    hop: Variety | None = None


class RecipeStep(Change):
    planned_temp_c: Celsius | None = None
    planned_min: Minutes | None = None


class NewRecipe(Change):
    name: Name
    malts: list[RecipeMalt] = []
    hops: list[RecipeHop] = []
    yeast: Variety | None = None
    main_water_l: Liters | None = None
    sparge_water_l: Liters | None = None
    mash_in_planned_c: Celsius | None = None
    mash_steps: list[RecipeStep] = []
    boil_min: Minutes | None = None
    notes: Notes | None = None


class Ingredient(Change):
    name: Text
    amount: float | None
    unit: Text
    boil_min: float | None = None


class Decoction(Change):
    volume_l: float | None
    temp_c: float | None
    resulting_temp_c: float | None
    rest_min: float | None


class Details(Change):
    """What a batch has no field for. The page turns it into notes."""

    source: Text
    author: Text | None
    style: Text | None
    wort_volume_l: float | None
    original_plato: float | None
    bitterness_ibu: float | None
    mash_out_c: float | None
    fermentation_temp: Text | None  # as written, like "18-20"
    attenuation_pct: float | None
    carbonation_g_l: float | None
    mash_method: Literal["infusion", "decoction"]
    decoctions: list[Decoction]
    ingredients: list[Ingredient]
    description: Text | None
    remarks: Text | None


class Recipe(NewRecipe):
    details: Details
