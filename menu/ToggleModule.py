from ..Core.ModuleTypes import ModuleTypes
from ..values.BooleanModule import BooleanModule


class ToggleModule ( BooleanModule ):
	"""
	Menu toggle ( checkbox, switch ).
	Same as BooleanModule, typed so views and GUIs can tell it apart.
	"""

	type = "ToggleModule"


ModuleTypes.register( ToggleModule )
