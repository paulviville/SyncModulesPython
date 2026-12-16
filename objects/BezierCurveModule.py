from ..Core.ModuleTypes import ModuleTypes
from .PointsModule import PointsModule


class BezierCurveModule ( PointsModule ):
	"""
	Control points of a Bezier curve, see PointsModule.
	Legacy, kept for compatibility.
	"""

	type = "BezierCurveModule"

	class commands ( PointsModule.commands ):
		pass


ModuleTypes.register( BezierCurveModule )
