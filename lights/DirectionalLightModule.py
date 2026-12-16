from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components
from .LightModule import LightModule


class DirectionalLightModule ( LightModule ):
	"""
	Parallel light from the module position toward target, given in the module space
	( it turns with the module ). [ 0, 0, 0 ], the default, shines along the local -Y axis ( down ).
	"""

	type = "DirectionalLightModule"

	class commands ( LightModule.commands ):
		setTarget = "SET_TARGET"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._target = [ 0, 0, 0 ]

		self.setOnCommand( self.commands.setTarget, lambda data: self.setTarget( data[ "target" ] ) )

	@property
	def target ( self ) -> list:
		"""
		:return: vec3, copy
		"""
		return self._target[ : ]

	def setTarget ( self, target, sync: bool=False ) -> None:
		"""
		:param target: vec3
		:param sync: send the command to the other peers
		"""
		self._target = components( target, 3 )

		self.onChange( self.commands.setTarget, { "target": self.target } )

		if sync is True:
			self.output( self.commands.setTarget, { "target": self.target } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"target": self.target
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "target" in state:
			self.setTarget( state[ "target" ] )


ModuleTypes.register( DirectionalLightModule )
