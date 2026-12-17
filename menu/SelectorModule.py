from ..Core.ModuleTypes import ModuleTypes
from ..values.TextLogModule import TextLogModule


class SelectorModule ( TextLogModule ):
	"""
	Menu selector: the TextLog entries are the options, plus the selected option.
	"""

	type = "SelectorModule"

	class commands ( TextLogModule.commands ):
		select = "SELECT"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._selected = None ## selected option UUID, or None

		self.setOnCommand( self.commands.select, lambda data: self.select( data.get( "UUID" ) ) )

	@property
	def selected ( self ):
		"""
		:returns: selected option UUID, or None
		"""
		return self._selected

	def select ( self, UUID, sync: bool=False ) -> None:
		"""
		The UUID is not checked against the options ( options may arrive later ).

		:param UUID: option UUID, None for no selection
		:param sync: send the command to the other peers
		"""
		self._selected = UUID

		self.onChange( self.commands.select, { "UUID": self._selected } )

		if sync is True:
			self.output( self.commands.select, { "UUID": self._selected } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"selected": self._selected
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "selected" in state:
			self.select( state[ "selected" ] )


ModuleTypes.register( SelectorModule )
