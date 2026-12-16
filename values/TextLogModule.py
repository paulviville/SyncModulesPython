from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import newUUID


class TextLogModule ( ModuleCore ):
	"""
	Ordered list of text entries ( chat, log ).

	Entry: `{ UUID, text, id }`, id is the author: the TextLogModule instance that added the entry.
	"""

	type = "TextLogModule"

	class commands ( ModuleCore.commands ):
		addText = "ADD_TEXT"
		removeText = "REMOVE_TEXT"
		updateText = "UPDATE_TEXT"
		clear = "CLEAR"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._id = newUUID( ) ### individual ID, not synchronized
		self._textLogs = { } ### textUUID -> { UUID, text, id }, in order

		self.setOnCommand( self.commands.addText, lambda data: self._addText( data[ "textLog" ] ) )
		self.setOnCommand( self.commands.removeText, lambda data: self.removeText( data[ "textLog" ] ) )
		self.setOnCommand( self.commands.updateText, lambda data: self.updateText( data[ "textLog" ] ) )
		self.setOnCommand( self.commands.clear, lambda data: self.clear( ) )

	@property
	def textLogs ( self ) -> list:
		"""
		:return: entries, copies, in order
		"""
		return [ { **textLog } for textLog in self._textLogs.values( ) ]

	def getTextLog ( self, textUUID: str ) -> dict:
		"""
		:param textUUID: entry UUID
		:return: entry, copy, empty if unknown
		"""
		return { **self._textLogs.get( textUUID, { } ) }

	def addText ( self, text: str, sync: bool=False ) -> None:
		"""
		Adds an entry authored by this instance.

		:param text: text of the entry
		:param sync: send the command to the other peers
		"""
		self._addText( { "UUID": newUUID( ), "text": text, "id": self._id }, sync )

	def removeText ( self, textLog: dict, sync: bool=False ) -> None:
		"""
		:param textLog: `{ UUID }`, ignored if unknown
		:param sync: send the command to the other peers
		"""
		UUID = textLog[ "UUID" ]
		if UUID not in self._textLogs:
			return

		del self._textLogs[ UUID ]

		self.onChange( self.commands.removeText, { "textLog": { "UUID": UUID } } )

		if sync is True:
			self.output( self.commands.removeText, { "textLog": { "UUID": UUID } } )

	def updateText ( self, textLog: dict, sync: bool=False ) -> None:
		"""
		Changes the text of an entry, the author is kept.

		:param textLog: `{ UUID, text }`, ignored if unknown
		:param sync: send the command to the other peers
		"""
		UUID = textLog[ "UUID" ]
		if UUID not in self._textLogs:
			return

		self._textLogs[ UUID ][ "text" ] = textLog[ "text" ]

		self.onChange( self.commands.updateText, { "textLog": self.getTextLog( UUID ) } )

		if sync is True:
			self.output( self.commands.updateText, { "textLog": self.getTextLog( UUID ) } )

	def clear ( self, sync: bool=False ) -> None:
		"""
		Removes every entry.

		:param sync: send the command to the other peers
		"""
		self._textLogs.clear( )

		self.onChange( self.commands.clear, { } )

		if sync is True:
			self.output( self.commands.clear, { } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"textLogs": self.textLogs
		}

	def setState ( self, state: dict ) -> None:
		"""
		Replaces every entry.

		:param state: same shape as getState
		"""
		super( ).setState( state )
		if "textLogs" in state:
			self.clear( )
			for textLog in state[ "textLogs" ]:
				### old peers could send null entries for removed texts
				if textLog:
					self._addText( textLog )

	def _addText ( self, textLog: dict, sync: bool=False ) -> None:
		"""
		Adds or replaces an entry, keeping its author. Also used for received entries.

		:param textLog: `{ UUID, text, id }`
		:param sync: send the command to the other peers
		"""
		UUID = textLog[ "UUID" ]
		self._textLogs[ UUID ] = { "UUID": UUID, "text": textLog[ "text" ], "id": textLog.get( "id" ) }

		self.onChange( self.commands.addText, { "textLog": self.getTextLog( UUID ) } )

		if sync is True:
			self.output( self.commands.addText, { "textLog": self.getTextLog( UUID ) } )


ModuleTypes.register( TextLogModule )
