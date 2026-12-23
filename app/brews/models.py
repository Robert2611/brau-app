"""What can be written to a batch. The fields of a model are the writable
columns of its table. Everything but the name may be empty (None)."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NAME_LENGTH = 100

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=NAME_LENGTH)]
Notes = Annotated[str, StringConstraints(max_length=20_000)]
Day = Annotated[date, Field(ge=date(2000, 1, 1), le=date(2999, 12, 31))]
Reference = Annotated[int, Field(ge=1, le=2**63 - 1)]
Liters = Annotated[float, Field(ge=0, le=10_000)]
Kilograms = Annotated[float, Field(ge=0, le=10_000)]
Grams = Annotated[float, Field(ge=0, le=100_000)]
Percent = Annotated[float, Field(ge=0, le=100)]
Celsius = Annotated[float, Field(ge=0, le=110)]
Minutes = Annotated[float, Field(ge=0, le=100_000)]


class Change(BaseModel):
    """Only the fields that were sent count (exclude_unset)."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class NewBrew(Change):
    name: Name


class BrewChange(Change):
    name: Name = ""  # the default is never used
    brew_date: Day | None = None
    planned_volume_l: Liters | None = None
    yeast_id: Reference | None = None
    yeast_g: Grams | None = None
    main_water_l: Liters | None = None
    sparge_water_l: Liters | None = None
    mash_in_planned_c: Celsius | None = None
    boil_min: Minutes | None = None
    notes: Notes | None = None


class MaltRow(Change):
    malt_id: Reference | None = None
    amount_kg: Kilograms | None = None


class HopRow(Change):
    hop_id: Reference | None = None
    amount_g: Grams | None = None
    time_min: Minutes | None = None
    type: Literal["first_wort", "boil", "whirlpool", "dry_hop"] = "boil"
    alpha_pct: Percent | None = None


class MashStepRow(Change):
    planned_temp_c: Celsius | None = None
    planned_min: Minutes | None = None
