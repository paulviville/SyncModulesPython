from ..Core.utils import components, toPlain
from ..objects.ObjectModule import ObjectModule


class LightModule ( ObjectModule ):
	"""
	Abstract light: color and intensity. Not registered, use a concrete light type.
	"""

	type = "LightModule"

	class commands ( ObjectModule.commands ):
		setColor = "SET_COLOR"
		setIntensity = "SET_INTENSITY"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._color = [ 1, 1, 1 ]
		self._intensity = 1

		self.setOnCommand( self.commands.setColor, lambda data: self.setColor( data[ "color" ] ) )
		self.setOnCommand( self.commands.setIntensity, lambda data: self.setIntensity( data[ "intensity" ] ) )

	@property
	def color ( self ) -> list:
		"""
		:return: rgb, copy
		"""
		return self._color[ : ]

	@property
	def intensity ( self ) -> float:
		return self._intensity

	def setColor ( self, color, sync: bool=False ) -> None:
		"""
		:param color: rgb, 0 to 1
		:param sync: send the command to the other peers
		"""
		self._color = components( color, 3 )

		self.onChange( self.commands.setColor, { "color": self.color } )

		if sync is True:
			self.output( self.commands.setColor, { "color": self.color } )

	def setIntensity ( self, intensity: float, sync: bool=False ) -> None:
		"""
		:param intensity: light intensity
		:param sync: send the command to the other peers
		"""
		self._intensity = toPlain( intensity )

		self.onChange( self.commands.setIntensity, { "intensity": self.intensity } )

		if sync is True:
			self.output( self.commands.setIntensity, { "intensity": self.intensity } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"color": self.color,
			"intensity": self.intensity
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "color" in state:
			self.setColor( state[ "color" ] )
		if "intensity" in state:
			self.setIntensity( state[ "intensity" ] )


### Abstract type, not registered in ModuleTypes
