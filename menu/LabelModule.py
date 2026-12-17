from ..Core.ModuleTypes import ModuleTypes
from ..values.TextModule import TextModule


class LabelModule ( TextModule ):
	"""
	Menu read-only text.
	Same as TextModule, typed so views and GUIs can tell it apart.
	"""

	type = "LabelModule"


ModuleTypes.register( LabelModule )
