from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import truthy


class BooleanModule ( ModuleCore ):
	"""
	Boolean value, replaces SwitchModule.
	"""

	type = "BooleanModule"

	class commands ( ModuleCore.commands ):
		setValue = "SET_VALUE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._value = False

		self.setOnCommand( self.commands.setValue, lambda data: self.setValue( data.get( "value" ) ) )

	@property
	def value ( self ) -> bool:
		return self._value

	def setValue ( self, value, sync: bool=False ) -> None:
		"""
		:param value: coerced to a boolean ( JS truthiness )
		:param sync: send the command to the other peers
		"""
		self._value = truthy( value )

		self.onChange( self.commands.setValue, { "value": self.value } )

		if sync is True:
			self.output( self.commands.setValue, { "value": self.value } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"value": self.value
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "value" in state:
			self.setValue( state[ "value" ] )


ModuleTypes.register( BooleanModule )
