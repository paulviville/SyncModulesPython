from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain


class ScalarModule ( ModuleCore ):
	"""
	Single number value.
	"""

	type = "ScalarModule"

	class commands ( ModuleCore.commands ):
		updateValue = "UPDATE_VALUE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._value = 0

		self.setOnCommand( self.commands.updateValue, lambda data: self.updateValue( data[ "value" ] ) )

	@property
	def value ( self ) -> float:
		return self._value

	def updateValue ( self, value: float, sync: bool=False ) -> None:
		"""
		:param value: new value
		:param sync: send the command to the other peers
		"""
		self._value = toPlain( value )

		self.onChange( self.commands.updateValue, { "value": self.value } )

		if sync is True:
			self.output( self.commands.updateValue, { "value": self.value } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"value": self.value
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "value" in state:
			self.updateValue( state[ "value" ] )


ModuleTypes.register( ScalarModule )
