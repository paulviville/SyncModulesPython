from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes


class TextModule ( ModuleCore ):
	"""
	Single string.
	"""

	type = "TextModule"

	class commands ( ModuleCore.commands ):
		updateText = "UPDATE_TEXT"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._text = ""

		self.setOnCommand( self.commands.updateText, lambda data: self.updateText( data[ "text" ] ) )

	@property
	def text ( self ) -> str:
		return self._text

	def updateText ( self, text: str, sync: bool=False ) -> None:
		"""
		:param text: new text
		:param sync: send the command to the other peers
		"""
		self._text = text

		self.onChange( self.commands.updateText, { "text": self.text } )

		if sync is True:
			self.output( self.commands.updateText, { "text": self.text } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"text": self.text
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "text" in state:
			self.updateText( state[ "text" ] )


ModuleTypes.register( TextModule )
