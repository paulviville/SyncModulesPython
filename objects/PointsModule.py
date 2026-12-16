from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import orDefault, toPlain


class PointsModule ( ModuleCore ):
	"""
	Points by UUID with their positions. Point: `{ UUID, position: [ x, y, z ] }`.
	onChange data is `{ points: every point }`, not only the changed ones.
	Legacy, kept for compatibility.
	"""

	type = "PointsModule"

	class commands ( ModuleCore.commands ):
		addPoints = "ADD_POINTS"
		removePoints = "REMOVE_POINTS"
		updatePoints = "UPDATE_POINTS"
		clear = "CLEAR"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._points = { } ### UUID -> [ x, y, z ]

		self.setOnCommand( self.commands.addPoints, lambda data: self.addPoints( data[ "points" ] ) )
		self.setOnCommand( self.commands.removePoints, lambda data: self.removePoints( data[ "points" ] ) )
		self.setOnCommand( self.commands.updatePoints, lambda data: self.updatePoints( data[ "points" ] ) )
		self.setOnCommand( self.commands.clear, lambda data: self.clear( ) )

	@property
	def pointsUUIDs ( self ) -> list:
		return [ *self._points ]

	@property
	def points ( self ) -> list:
		"""
		:return: every point, copies
		"""
		return [ { "UUID": UUID, "position": [ *position ] } for UUID, position in self._points.items( ) ]

	def getPoint ( self, pointUUID ):
		"""
		:param pointUUID: point UUID
		:return: position, not copied, None if unknown
		"""
		return self._points.get( pointUUID )

	@staticmethod
	def _position ( position ) -> list:
		position = toPlain( list( position ) )
		return [ orDefault( position, i, 0 ) for i in range( 3 ) ]

	def addPoints ( self, points: list, sync: bool=False ) -> None:
		"""
		:param points: `[ { UUID, position } ]`, adds or replaces
		:param sync: send the command to the other peers
		"""
		for point in points:
			self._points[ point[ "UUID" ] ] = self._position( point[ "position" ] )

		self.onChange( self.commands.addPoints, { "points": self.points } )

		if sync is True:
			self.output( self.commands.addPoints, { "points": toPlain( points ) } )

	def removePoints ( self, points: list, sync: bool=False ) -> None:
		"""
		:param points: `[ { UUID } ]`
		:param sync: send the command to the other peers
		"""
		for point in points:
			self._points.pop( point[ "UUID" ], None )

		self.onChange( self.commands.removePoints, { "points": self.points } )

		if sync is True:
			self.output( self.commands.removePoints, { "points": toPlain( points ) } )

	def updatePoints ( self, points: list, sync: bool=False ) -> None:
		"""
		:param points: `[ { UUID, position } ]`, unknown UUIDs are ignored
		:param sync: send the command to the other peers
		"""
		for point in points:
			if point[ "UUID" ] in self._points:
				self._points[ point[ "UUID" ] ] = self._position( point[ "position" ] )

		self.onChange( self.commands.updatePoints, { "points": self.points } )

		if sync is True:
			self.output( self.commands.updatePoints, { "points": toPlain( points ) } )

	def clear ( self, sync: bool=False ) -> None:
		"""
		:param sync: send the command to the other peers
		"""
		self._points.clear( )

		self.onChange( self.commands.clear, { "points": self.points } )

		if sync is True:
			self.output( self.commands.clear, { } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"points": self.points
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "points" in state:
			self.addPoints( state[ "points" ] )


ModuleTypes.register( PointsModule )
