from ..Core.ModuleTypes import ModuleTypes
from .ObjectModule import ObjectModule


class ImageModule ( ObjectModule ):
	"""
	Image ( data URL or URL ) placed in the scene graph.
	"""

	type = "ImageModule"

	class commands ( ObjectModule.commands ):
		setImage = "SET_IMAGE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._image = None

		self.setOnCommand( self.commands.setImage, lambda data: self.setImage( data.get( "image" ) ) )

	@property
	def image ( self ) -> str:
		"""
		:return: data URL or URL, None if unset
		"""
		return self._image

	def setImage ( self, image: str, sync: bool=False ) -> None:
		"""
		:param image: data URL ( `data:image/png;base64,...` ) or URL, None to unset
		:param sync: send the command to the other peers
		"""
		self._image = image

		self.onChange( self.commands.setImage, { "image": self.image } )

		if sync is True:
			self.output( self.commands.setImage, self._imageField( ) )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			**self._imageField( )
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "image" in state:
			self.setImage( state[ "image" ] )

	def _imageField ( self ) -> dict:
		"""
		:return: `{ image }`, empty if unset: peers would try to load null
		"""
		return { "image": self._image } if self._image is not None else { }


ModuleTypes.register( ImageModule )
