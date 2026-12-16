from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components


class Vector3Module ( ModuleCore ):
	"""
	Three numbers, missing components are 0.
	"""

	type = "Vector3Module"

	class commands ( ModuleCore.commands ):
		updateVector = "UPDATE_VECTOR"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._vector = [ 0, 0, 0 ]

		self.setOnCommand( self.commands.updateVector, lambda data: self.updateVector( data[ "vector" ] ) )

	@property
	def vector ( self ) -> list:
		"""
		:return: copy
		"""
		return self._vector[ : ]

	def updateVector ( self, vector, sync: bool=False ) -> None:
		"""
		:param vector: [ x, y, z ]
		:param sync: send the command to the other peers
		"""
		self._vector = components( vector, 3 )

		self.onChange( self.commands.updateVector, { "vector": self.vector } )

		if sync is True:
			self.output( self.commands.updateVector, { "vector": self.vector } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"vector": self.vector
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "vector" in state:
			self.updateVector( state[ "vector" ] )


ModuleTypes.register( Vector3Module )
