import math

from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from .PointLightModule import PointLightModule


class SpotLightModule ( PointLightModule ):
	"""
	Cone light from the module position, along the module's local -Y axis ( down when not rotated ):
	rotate the module to aim it.
	"""

	type = "SpotLightModule"

	class commands ( PointLightModule.commands ):
		setPenumbra = "SET_PENUMBRA"
		setAngle = "SET_ANGLE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._penumbra = 0
		self._angle = math.pi / 3

		self.setOnCommand( self.commands.setPenumbra, lambda data: self.setPenumbra( data[ "penumbra" ] ) )
		self.setOnCommand( self.commands.setAngle, lambda data: self.setAngle( data[ "angle" ] ) )

	@property
	def penumbra ( self ) -> float:
		return self._penumbra

	@property
	def angle ( self ) -> float:
		return self._angle

	def setPenumbra ( self, penumbra: float, sync: bool=False ) -> None:
		"""
		:param penumbra: 0 to 1
		:param sync: send the command to the other peers
		"""
		self._penumbra = toPlain( penumbra )

		self.onChange( self.commands.setPenumbra, { "penumbra": self.penumbra } )

		if sync is True:
			self.output( self.commands.setPenumbra, { "penumbra": self.penumbra } )

	def setAngle ( self, angle: float, sync: bool=False ) -> None:
		"""
		:param angle: radians
		:param sync: send the command to the other peers
		"""
		self._angle = toPlain( angle )

		self.onChange( self.commands.setAngle, { "angle": self.angle } )

		if sync is True:
			self.output( self.commands.setAngle, { "angle": self.angle } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"angle": self.angle,
			"penumbra": self.penumbra
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "penumbra" in state:
			self.setPenumbra( state[ "penumbra" ] )
		if "angle" in state:
			self.setAngle( state[ "angle" ] )


ModuleTypes.register( SpotLightModule )
