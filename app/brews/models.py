"""What can be written to a batch. The fields of a model are the writable
columns of its table. Everything but the name may be empty (None)."""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

NAME_LENGTH = 100

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=NAME_LENGTH)]
Notes = Annotated[str, StringConstraints(max_length=20_000)]
LabelText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
# not stripped: it is saved while it is typed
Description = Annotated[str, StringConstraints(max_length=300)]
Day = Annotated[date, Field(ge=date(2000, 1, 1), le=date(2999, 12, 31))]


def _real_moment(text: str) -> str:
    if datetime.fromisoformat(text).year < 2000:
        raise ValueError("too long ago")
    return text


# local time without seconds, like "2027-01-09T09:30"
Moment = Annotated[
    str, StringConstraints(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$"), AfterValidator(_real_moment)
]
Reference = Annotated[int, Field(ge=1, le=2**63 - 1)]
Liters = Annotated[float, Field(ge=0, le=10_000)]
Kilograms = Annotated[float, Field(ge=0, le=10_000)]
Grams = Annotated[float, Field(ge=0, le=100_000)]
Percent = Annotated[float, Field(ge=0, le=100)]
Celsius = Annotated[float, Field(ge=0, le=110)]
Plato = Annotated[float, Field(ge=0, le=100)]
Minutes = Annotated[float, Field(ge=0, le=100_000)]


class Change(BaseModel):
    """Only the fields that were sent count (exclude_unset)."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class NewBrew(Change):
    name: Name


class BrewChange(Change):
    # the defaults of fields that can't be empty are never used
    name: Name = ""
    status: Literal["open", "done"] = "open"
    archived: bool = False
    brew_date: Day | None = None
    planned_volume_l: Liters | None = None
    yeast_id: Reference | None = None
    yeast_g: Grams | None = None
    main_water_l: Liters | None = None
    sparge_water_l: Liters | None = None
    mash_in_planned_c: Celsius | None = None
    mash_in_measured_c: Celsius | None = None
    mash_in_at: Moment | None = None
    iodine_ok: bool = False
    boil_min: Minutes | None = None
    boil_started_at: Moment | None = None
    fermentation_start: Day | None = None
    fermentation_temp_c: Celsius | None = None
    actual_volume_l: Liters | None = None
    bottled_on: Day | None = None
    sugar_g_per_bottle: Grams | None = None
    bottle_size_l: Liters | None = None
    notes: Notes | None = None
    description: Description | None = None
    label_name: Name | None = None
    label_malts: LabelText | None = None
    label_hops: LabelText | None = None
    label_yeast: LabelText | None = None
    label_alcohol: LabelText | None = None
    label_plato: LabelText | None = None
    label_bitterness: LabelText | None = None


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
    measured_temp_c: Celsius | None = None
    measured_min: Minutes | None = None
    started_at: Moment | None = None
    ended_at: Moment | None = None


MeasuringPoint = Literal["pre_boil", "post_boil", "post_fermentation"]


class MeasurementChange(Change):
    plato: Plato | None = None
    plato_optical: Plato | None = None
    volume_l: Liters | None = None
