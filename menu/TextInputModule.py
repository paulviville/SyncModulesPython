from ..Core.ModuleTypes import ModuleTypes
from ..values.TextModule import TextModule


class TextInputModule ( TextModule ):
	"""
	Menu text field.
	Same as TextModule, typed so views and GUIs can tell it apart.
	"""

	type = "TextInputModule"


ModuleTypes.register( TextInputModule )
