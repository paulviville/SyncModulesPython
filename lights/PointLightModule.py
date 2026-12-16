from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from .LightModule import LightModule


class PointLightModule ( LightModule ):
	"""
	Omnidirectional light at the module position.
	"""

	type = "PointLightModule"

	class commands ( LightModule.commands ):
		setDistance = "SET_DISTANCE"
		setDecay = "SET_DECAY"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._distance = 0
		self._decay = 2

		self.setOnCommand( self.commands.setDistance, lambda data: self.setDistance( data[ "distance" ] ) )
		self.setOnCommand( self.commands.setDecay, lambda data: self.setDecay( data[ "decay" ] ) )

	@property
	def distance ( self ) -> float:
		return self._distance

	@property
	def decay ( self ) -> float:
		return self._decay

	def setDistance ( self, distance: float, sync: bool=False ) -> None:
		"""
		:param distance: 0: no limit
		:param sync: send the command to the other peers
		"""
		self._distance = toPlain( distance )

		self.onChange( self.commands.setDistance, { "distance": self.distance } )

		if sync is True:
			self.output( self.commands.setDistance, { "distance": self.distance } )

	def setDecay ( self, decay: float, sync: bool=False ) -> None:
		"""
		:param decay: attenuation exponent
		:param sync: send the command to the other peers
		"""
		self._decay = toPlain( decay )

		self.onChange( self.commands.setDecay, { "decay": self.decay } )

		if sync is True:
			self.output( self.commands.setDecay, { "decay": self.decay } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"distance": self.distance,
			"decay": self.decay
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "distance" in state:
			self.setDistance( state[ "distance" ] )
		if "decay" in state:
			self.setDecay( state[ "decay" ] )


ModuleTypes.register( PointLightModule )
