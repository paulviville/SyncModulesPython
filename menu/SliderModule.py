from ..Core.ModuleTypes import ModuleTypes
from ..values.ScalarModule import ScalarModule


class SliderModule ( ScalarModule ):
	"""
	Menu slider: a ScalarModule with a range.
	The value is not clamped here ( views clamp ), so out of range values from other peers are kept.
	"""

	type = "SliderModule"

	class commands ( ScalarModule.commands ):
		setRange = "SET_RANGE"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._min = 0
		self._max = 1
		self._step = 0 ## 0: continuous

		self.setOnCommand( self.commands.setRange, lambda data: self.setRange( data ) )

	@property
	def min ( self ) -> float:
		return self._min

	@property
	def max ( self ) -> float:
		return self._max

	@property
	def step ( self ) -> float:
		"""
		:returns: 0 for continuous
		"""
		return self._step

	def setRange ( self, range: dict, sync: bool=False ) -> None:
		"""
		Missing fields keep their current value.

		:param range: { min?, max?, step? }
		:param sync: send the command to the other peers
		"""
		self._min = range.get( "min", self._min )
		self._max = range.get( "max", self._max )
		self._step = range.get( "step", self._step )

		data = { "min": self._min, "max": self._max, "step": self._step }
		self.onChange( self.commands.setRange, data )

		if sync is True:
			self.output( self.commands.setRange, { **data } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"min": self._min,
			"max": self._max,
			"step": self._step
		}

	def setState ( self, state: dict ) -> None:
		if "min" in state or "max" in state or "step" in state:
			self.setRange( { key: state[ key ] for key in ( "min", "max", "step" ) if key in state } )
		super( ).setState( state )


ModuleTypes.register( SliderModule )
