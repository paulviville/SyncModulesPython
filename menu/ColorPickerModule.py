from ..Core.ModuleTypes import ModuleTypes
from ..values.ColorModule import ColorModule


class ColorPickerModule ( ColorModule ):
	"""
	Menu color picker.
	Same as ColorModule, typed so views and GUIs can tell it apart.
	"""

	type = "ColorPickerModule"


ModuleTypes.register( ColorPickerModule )
