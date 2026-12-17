from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components


class ColorModule ( ModuleCore ):
	"""
	Color value, rgba from 0 to 1 ( same format and command as OPrimitiveModule ).
	"""

	type = "ColorModule"

	class commands ( ModuleCore.commands ):
		setColor = "SET_COLOR"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._color = [ 1, 1, 1, 1 ]

		self.setOnCommand( self.commands.setColor, lambda data: self.setColor( data[ "color" ] ) )

	@property
	def color ( self ) -> list:
		"""
		:returns: rgba copy
		"""
		return self._color[ : ]

	def setColor ( self, color, sync: bool=False ) -> None:
		"""
		Missing components are set to 0.

		:param color: rgba, 0 to 1
		:param sync: send the command to the other peers
		"""
		self._color = components( color, 4 )

		self.onChange( self.commands.setColor, { "color": self.color } )

		if sync is True:
			self.output( self.commands.setColor, { "color": self.color } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"color": self.color
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "color" in state:
			self.setColor( state[ "color" ] )


ModuleTypes.register( ColorModule )
