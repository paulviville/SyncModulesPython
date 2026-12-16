from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components


class LineModule ( ModuleCore ):
	"""
	Segment from origin to end.
	"""

	type = "LineModule"

	class commands ( ModuleCore.commands ):
		updateLine = "UPDATE_LINE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._origin = [ 0, 0, 0 ]
		self._end = [ 0, 0, 0 ]

		self.setOnCommand( self.commands.updateLine, lambda data: self.updateLine( data[ "line" ] ) )

	@property
	def line ( self ) -> dict:
		"""
		:return: `{ origin, end }`, copy
		"""
		return {
			"origin": self._origin[ : ],
			"end": self._end[ : ]
		}

	def updateLine ( self, line: dict, sync: bool=False ) -> None:
		"""
		:param line: `{ origin?, end? }`, vec3 each, missing fields are unchanged
		:param sync: send the command to the other peers
		"""
		origin = line.get( "origin" )
		end = line.get( "end" )

		if origin is not None:
			self._origin = components( origin, 3 )
		if end is not None:
			self._end = components( end, 3 )

		self.onChange( self.commands.updateLine, { "line": self.line } )

		if sync is True:
			self.output( self.commands.updateLine, { "line": self.line } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"line": self.line
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "line" in state:
			self.updateLine( state[ "line" ] )


ModuleTypes.register( LineModule )
