from ..Core.ModuleTypes import ModuleTypes
from .PointsModule import PointsModule


class BezierPatchModule ( PointsModule ):
	"""
	Control points of a Bezier patch, created as a flat 4 x 4 grid ( UUIDs 0 to 15, numbers ).
	Legacy, kept for compatibility.
	"""

	type = "BezierPatchModule"

	class commands ( PointsModule.commands ):
		pass

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		coordinates = [ -1.5, -0.5, 0.5, 1.5 ]
		self.addPoints( [
			{ "UUID": 4 * row + column, "position": [ coordinates[ column ], coordinates[ row ], 0 ] }
			for row in range( 4 ) for column in range( 4 )
		] )


ModuleTypes.register( BezierPatchModule )
