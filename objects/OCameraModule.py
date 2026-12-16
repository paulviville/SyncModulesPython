from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain, truthy
from .ObjectModule import ObjectModule


class OCameraModule ( ObjectModule ):
	"""
	Perspective camera placed in the scene graph ( eg: attached to a DisplaysModule ).
	Explicit matrices, when set, override the transform and the fov based projection
	( off axis frustums ).

	Camera: `{ fov ( degrees ), aspect, near, far }`.
	Matrices: `{ view?, projection? }`, 16 floats each, column major, view from the parent space.
	"""

	type = "OCameraModule"

	class commands ( ObjectModule.commands ):
		updateCamera = "UPDATE_CAMERA"
		updateMatrix = "UPDATE_MATRIX"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._fov = 50
		self._aspect = 4/3
		self._near = 0.1
		self._far = 1 ### TODO: confirm, three.js default is 2000

		self._view = None ### 16 floats, None until set
		self._projection = None ### 16 floats, None until set

		self.setOnCommand( self.commands.updateCamera, lambda data: self.updateCamera( data[ "camera" ] ) )
		self.setOnCommand( self.commands.updateMatrix, lambda data: self.updateMatrix( data[ "matrices" ] ) )

	@property
	def camera ( self ) -> dict:
		"""
		:return: `{ fov, aspect, near, far }`, copy
		"""
		return {
			"fov": self._fov,
			"aspect": self._aspect,
			"near": self._near,
			"far": self._far
		}

	@property
	def matrices ( self ) -> dict:
		"""
		:return: `{ view?, projection? }`, copies, only the matrices set
		"""
		matrices = { }
		if self._view is not None:
			matrices[ "view" ] = [ *self._view ]
		if self._projection is not None:
			matrices[ "projection" ] = [ *self._projection ]
		return matrices

	def updateCamera ( self, camera: dict, sync: bool=False ) -> None:
		"""
		:param camera: `{ fov?, aspect?, near?, far? }`, missing fields are unchanged
		:param sync: send the command to the other peers
		"""
		if "fov" in camera:
			self._fov = camera[ "fov" ]
		if "aspect" in camera:
			self._aspect = camera[ "aspect" ]
		if "near" in camera:
			self._near = camera[ "near" ]
		if "far" in camera:
			self._far = camera[ "far" ]

		self.onChange( self.commands.updateCamera, { "camera": self.camera } )

		if sync is True:
			self.output( self.commands.updateCamera, { "camera": self.camera } )

	def updateMatrix ( self, matrices: dict, sync: bool=False ) -> None:
		"""
		:param matrices: `{ view?, projection? }`, missing matrices are unchanged, numpy arrays
			have to be flattened column by column first ( numpy: `matrix.T.ravel( )` )
		:param sync: send the command to the other peers
		"""
		if truthy( matrices.get( "view" ) ):
			self._view = toPlain( list( matrices[ "view" ] ) )
		if truthy( matrices.get( "projection" ) ):
			self._projection = toPlain( list( matrices[ "projection" ] ) )

		self.onChange( self.commands.updateMatrix, { "matrices": self.matrices } )

		if sync is True:
			self.output( self.commands.updateMatrix, { "matrices": self.matrices } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"camera": self.camera,
			"matrices": self.matrices
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "camera" in state:
			self.updateCamera( state[ "camera" ] )
		if "matrices" in state:
			self.updateMatrix( state[ "matrices" ] )


ModuleTypes.register( OCameraModule )
