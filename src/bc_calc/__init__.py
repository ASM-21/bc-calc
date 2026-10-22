"""bc-calc: an explained, sourced Battle Cats stat, damage and DPS calculator.

Every calculation returns a Result with its value, basis, verification status
and the steps that produced it. Anything bc-calc does not model raises
UnsupportedMechanic instead of returning a plausible number.

Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The
Battle Cats, its names and its game data are the property of PONOS.
"""

from bc_calc.errors import BcCalcError, InputError, ReadingsDisagree, UnsupportedMechanic
from bc_calc.labels import Basis, Status
from bc_calc.result import Expected, Result, Step

__version__ = "0.1.0"

__all__ = [
    "Basis",
    "BcCalcError",
    "Expected",
    "InputError",
    "ReadingsDisagree",
    "Result",
    "Status",
    "Step",
    "UnsupportedMechanic",
    "__version__",
]
