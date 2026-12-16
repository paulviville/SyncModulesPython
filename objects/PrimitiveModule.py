from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import orDefault, toPlain
from .TransformModule import TransformModule


class PrimitiveModule ( TransformModule ):
	"""
	Basic shape with a color and a transform. OPrimitiveModule is the scene graph version.
	Legacy, kept for compatibility.
	"""

	type = "PrimitiveModule"

	class commands ( TransformModule.commands ):
		updatePrimitive = "UPDATE_PRIMITIVE"
		updateColor = "UPDATE_COLOR"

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

		self.setOnCommand( self.commands.updatePrimitive, lambda data: self.updatePrimitive( data[ "primitive" ] ) )
		self.setOnCommand( self.commands.updateColor, lambda data: self.updateColor( data[ "color" ] ) )

	@property
	def primitive ( self ) -> str:
		return self._primitive

	@property
	def color ( self ) -> list:
		"""
		:return: rgba, copy
		"""
		return [ *self._color ]

	def updatePrimitive ( self, primitive: str, sync: bool=False ) -> None:
		"""
		:param primitive: one of primitiveTypes, not checked ( as in JS )
		:param sync: send the command to the other peers
		"""
		self._primitive = primitive

		self.onChange( self.commands.updatePrimitive, { "primitive": self.primitive } )

		if sync is True:
			self.output( self.commands.updatePrimitive, { "primitive": self.primitive } )

	def updateColor ( self, color, sync: bool=False ) -> None:
		"""
		:param color: rgba, missing or falsy components become 0
		:param sync: send the command to the other peers
		"""
		color = toPlain( list( color ) )
		self._color = [ orDefault( color, i, 0 ) for i in range( 4 ) ]

		self.onChange( self.commands.updateColor, { "color": self.color } )

		if sync is True:
			self.output( self.commands.updateColor, { "color": self.color } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"primitive": self.primitive,
			"color": self.color
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "primitive" in state:
			self.updatePrimitive( state[ "primitive" ] )
		if "color" in state:
			self.updateColor( state[ "color" ] )


ModuleTypes.register( PrimitiveModule )
