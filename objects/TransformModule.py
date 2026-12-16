from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components


class TransformModule ( ModuleCore ):
	"""
	Translation, rotation, scale. Base of every placed module.

	Transform: `{ translation: vec3, rotation: quaternion [ x, y, z, w ], scale: vec3 }`.
	Blender quaternions are ordered [ w, x, y, z ]: reorder them.
	"""

	type = "TransformModule"

	class commands ( ModuleCore.commands ):
		updateTransform = "UPDATE_TRANSFORM"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._translation = [ 0, 0, 0 ]
		self._rotation = [ 0, 0, 0, 1 ]
		self._scale = [ 1, 1, 1 ]

		self.setOnCommand( self.commands.updateTransform, lambda data: self.updateTransform( data[ "transform" ] ) )

	@property
	def transform ( self ) -> dict:
		"""
		:return: `{ translation, rotation, scale }`, copy
		"""
		return {
			"translation": self._translation[ : ],
			"rotation": self._rotation[ : ],
			"scale": self._scale[ : ]
		}

	def updateTransform ( self, transform: dict, sync: bool=False ) -> None:
		"""
		:param transform: `{ translation?, rotation?, scale? }`, missing fields are unchanged,
			missing components default to 0 ( scale: 1 )
		:param sync: send the command to the other peers
		"""
		translation = transform.get( "translation" )
		rotation = transform.get( "rotation" )
		scale = transform.get( "scale" )

		if translation is not None:
			self._translation = components( translation, 3 )
		if rotation is not None:
			self._rotation = components( rotation, 4 )
		if scale is not None:
			self._scale = components( scale, 3, 1 )

		self.onChange( self.commands.updateTransform, { "transform": self.transform } )

		if sync is True:
			self.output( self.commands.updateTransform, { "transform": self.transform } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"transform": self.transform
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "transform" in state:
			self.updateTransform( state[ "transform" ] )


ModuleTypes.register( TransformModule )
