from .Core.ModuleCore import ModuleCore

class PointsModule ( ModuleCore ):
	_type = "PointsModule"
	class commands ( ModuleCore.commands ):
		addPoints = "ADD_POINTS"
		removePoints = "REMOVE_POINTS"
		updatePoints = "UPDATE_POINTS"
		clear = "CLEAR"

	def __init__(self, UUID):
		super( ).__init__( UUID )

		self._points = { } ### UUID -> [ x, y, z ]

		self.setOnCommand( self.commands.addPoints, self.addPoints )
		self.setOnCommand( self.commands.updatePoints, self.updatePoints )
		self.setOnCommand( self.commands.removePoints, self.removePoints )
		self.setOnCommand( self.commands.clear, self.clear )

	@property
	def points ( self ):
		return [ { "UUID": UUID, "position": position[:] } for UUID, position in self._points.items( ) ]
	
	@property
	def pointsUUIDs ( self ):
		return list( self._points )
	
	def getPoint ( self, pointUUID ):
		return self._points.get( pointUUID )
	
	def addPoints ( self, points, sync=False ):
		for point in points:
			self._points[ point["UUID"] ] = point["position"][:]

		self.onChange( self.commands.addPoints, self.points )

		if sync is True:
			self.output( self.commands.addPoints, { "points": self.points } )

		print( self.points )

	def removePoints ( self, points, sync=False ):
		for point in points:
			self._points.pop( point[ "UUID" ] )
		
		self.onChange( self.commands.removePoints, self.points )

		if sync is True:
			self.output( self.commands.removePoints, { "points": self.points } )

		print( self.points )

	def updatePoints ( self, points, sync=False ):
		print("TODO")

	def clear ( self, sync=False ):
		self._points.clear( )

		self.onChange( self.commands.clear, self.points )

		if sync is True:
			self.output( self.commands.clear, { } )

		print( self.points )