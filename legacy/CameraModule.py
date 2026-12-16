from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from ..objects.TransformModule import TransformModule


class CameraModule ( TransformModule ):
	"""
	Perspective camera with a transform.

	Camera: `{ fov: degrees, aspect, near, far }`.
	"""

	type = "CameraModule"

	class commands ( TransformModule.commands ):
		updateCamera = "UPDATE_CAMERA"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._fov = 50
		self._aspect = 4/3
		self._near = 0.1
		self._far = 1

		self.setOnCommand( self.commands.updateCamera, lambda data: self.updateCamera( data[ "camera" ] ) )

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

	def updateCamera ( self, camera: dict, sync: bool=False ) -> None:
		"""
		:param camera: `{ fov?, aspect?, near?, far? }`, missing fields are unchanged
		:param sync: send the command to the other peers
		"""
		fov = camera.get( "fov" )
		aspect = camera.get( "aspect" )
		near = camera.get( "near" )
		far = camera.get( "far" )

		if fov is not None:
			self._fov = toPlain( fov )
		if aspect is not None:
			self._aspect = toPlain( aspect )
		if near is not None:
			self._near = toPlain( near )
		if far is not None:
			self._far = toPlain( far )

		self.onChange( self.commands.updateCamera, { "camera": self.camera } )

		if sync is True:
			self.output( self.commands.updateCamera, { "camera": self.camera } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"camera": self.camera
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "camera" in state:
			self.updateCamera( state[ "camera" ] )


ModuleTypes.register( CameraModule )
