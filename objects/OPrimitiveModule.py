from ..Core.ModuleCore import logger
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components, constantsValues
from .ObjectModule import ObjectModule


class OPrimitiveModule ( ObjectModule ):
	"""
	Basic shape with a color, placed in the scene graph.
	"""

	type = "OPrimitiveModule"

	class commands ( ObjectModule.commands ):
		setPrimitive = "SET_PRIMITIVE"
		setColor = "SET_COLOR"

	class primitiveTypes:
		Sphere = "Sphere"
		Cube = "Cube"
		Cone = "Cone"
		Cylinder = "Cylinder"
		Capsule = "Capsule"
		Quad = "Quad"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._primitive = self.primitiveTypes.Sphere
		self._color = [ 1, 1, 1, 1 ]

		self.setOnCommand( self.commands.setPrimitive, lambda data: self.setPrimitive( data[ "primitive" ] ) )
		self.setOnCommand( self.commands.setColor, lambda data: self.setColor( data[ "color" ] ) )

	@property
	def primitive ( self ) -> str:
		"""
		:return: one of primitiveTypes
		"""
		return self._primitive

	@property
	def color ( self ) -> list:
		"""
		:return: rgba, copy
		"""
		return self._color[ : ]

	def setPrimitive ( self, primitive: str, sync: bool=False ) -> None:
		"""
		Unknown primitives are ignored with a warning.

		:param primitive: one of primitiveTypes
		:param sync: send the command to the other peers
		"""
		if primitive not in constantsValues( self.primitiveTypes ):
			logger.warning( f"OPrimitiveModule.setPrimitive - unknown primitive { primitive }" )
			return

		self._primitive = primitive

		self.onChange( self.commands.setPrimitive, { "primitive": self.primitive } )

		if sync is True:
			self.output( self.commands.setPrimitive, { "primitive": self.primitive } )

	def setColor ( self, color, sync: bool=False ) -> None:
		"""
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
			"primitive": self.primitive,
			"color": self.color
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "primitive" in state:
			self.setPrimitive( state[ "primitive" ] )
		if "color" in state:
			self.setColor( state[ "color" ] )


ModuleTypes.register( OPrimitiveModule )
