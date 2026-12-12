"""Secret text is literal; presentation-field normalization must never alter passwords."""
from typing import Annotated
from pydantic import StringConstraints

Password = Annotated[str, StringConstraints(strip_whitespace=False, max_length=128)]
