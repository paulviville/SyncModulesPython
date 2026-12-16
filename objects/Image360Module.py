from ..Core.ModuleTypes import ModuleTypes
from .ImageModule import ImageModule


class Image360Module ( ImageModule ):
	"""
	360 degrees image ( equirectangular ), same data as ImageModule, its own type for views.
	"""

	type = "Image360Module"

	class commands ( ImageModule.commands ):
		pass


ModuleTypes.register( Image360Module )
