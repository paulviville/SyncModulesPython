from ..Core.ModuleTypes import ModuleTypes
from .LightModule import LightModule


class AmbientLightModule ( LightModule ):
	"""
	Uniform light, the transform is unused.
	"""

	type = "AmbientLightModule"

	class commands ( LightModule.commands ):
		pass


ModuleTypes.register( AmbientLightModule )
