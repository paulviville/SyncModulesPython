from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes


class FileModule ( ModuleCore ):
	"""
	File `{ name, type, data }`, sent as a whole.
	Legacy, kept for compatibility.
	"""

	type = "FileModule"

	class commands ( ModuleCore.commands ):
		updateFile = "UPDATE_FILE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._file = None ### { name, type, data }

		self.setOnCommand( self.commands.updateFile, lambda data: self.updateFile( data[ "file" ] ) )

	@property
	def file ( self ) -> dict:
		"""
		:return: shallow copy, `{ }` if unset
		"""
		return dict( self._file ) if isinstance( self._file, dict ) else { }

	def updateFile ( self, file: dict, sync: bool=False ) -> None:
		"""
		:param file: `{ name, type, data }`
		:param sync: send the command to the other peers
		"""
		self._file = file

		self.onChange( self.commands.updateFile, { "file": self.file } )

		if sync is True:
			self.output( self.commands.updateFile, { "file": self.file } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"file": self.file
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "file" in state:
			self.updateFile( state[ "file" ] )


ModuleTypes.register( FileModule )
