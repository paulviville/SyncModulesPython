from ..Core.ModuleTypes import ModuleTypes
from ..values.TriggerModule import TriggerModule


class ButtonModule ( TriggerModule ):
	"""
	Menu button.
	Same as TriggerModule, typed so views and GUIs can tell it apart.
	"""

	type = "ButtonModule"


ModuleTypes.register( ButtonModule )
