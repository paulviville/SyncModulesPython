from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain


class SwitchModule ( ModuleCore ):
	"""
	Boolean value.
	"""

	type = "SwitchModule"

	class commands ( ModuleCore.commands ):
		toggle = "TOGGLE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._value = False

		self.setOnCommand( self.commands.toggle, lambda data: self.toggle( data[ "value" ] ) )

	@property
	def value ( self ) -> bool:
		return self._value

	def toggle ( self, value: bool, sync: bool=False ) -> None:
		"""
		Sets the value ( despite the name, the value is explicit ).

		:param value: new value
		:param sync: send the command to the other peers
		"""
		self._value = toPlain( value )

		self.onChange( self.commands.toggle, { "value": self.value } )

		if sync is True:
			self.output( self.commands.toggle, { "value": self.value } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"value": self.value
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "value" in state:
			self.toggle( state[ "value" ] )


ModuleTypes.register( SwitchModule )
