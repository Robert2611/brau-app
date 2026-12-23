"""What can be written to the master data. The fields of a model are the
writable columns of its table."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class MasterData(BaseModel):
    """Used for new entries, where name is required, and for changes, where
    only the fields that were sent count."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    name: Name
    archived: bool = False


class Hop(MasterData):
    default_alpha_pct: Annotated[float, Field(ge=0, le=100)] | None = None


class Malt(MasterData):
    color_ebc: Annotated[float, Field(ge=0, le=5000)] | None = None


class Yeast(MasterData):
    type: Literal["top", "bottom"] | None = None


# The default is never used: changes are read with exclude_unset.
class HopChange(Hop):
    name: Name = ""


class MaltChange(Malt):
    name: Name = ""


class YeastChange(Yeast):
    name: Name = ""
