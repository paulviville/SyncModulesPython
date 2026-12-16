from .AudioModule import AudioModule
from ..Core.ModuleCore import logger
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain


class PositionalAudioModule ( AudioModule ):
	"""
	Audio spatialized at the module position ( Web Audio PannerNode ): distance attenuation
	and directional cone.

	Cone, around the module +Z axis: `{ innerAngle, outerAngle, outerGain }`. Angles in degrees:
	full volume inside innerAngle, outerGain ( 0 to 1 ) outside outerAngle.
	"""

	type = "PositionalAudioModule"

	distanceModels = ( "linear", "inverse", "exponential" )

	class commands ( AudioModule.commands ):
		setRefDistance = "SET_REF_DISTANCE"
		setMaxDistance = "SET_MAX_DISTANCE"
		setRolloffFactor = "SET_ROLLOFF_FACTOR"
		setDistanceModel = "SET_DISTANCE_MODEL"
		setDirectionalCone = "SET_DIRECTIONAL_CONE"

	class changes ( AudioModule.changes ):
		### local changes, not commands: notified with setOnChange, never sent
		showHelper = "SHOW_HELPER" ### data { visible }, cone helper of the views

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._refDistance = 1
		self._maxDistance = 10000
		self._rolloffFactor = 1
		self._distanceModel = "inverse"
		self._cone = { "innerAngle": 360, "outerAngle": 360, "outerGain": 0 }
		self._helperVisible = True

		self.setOnCommand( self.commands.setRefDistance, lambda data: self.setRefDistance( data[ "refDistance" ] ) )
		self.setOnCommand( self.commands.setMaxDistance, lambda data: self.setMaxDistance( data[ "maxDistance" ] ) )
		self.setOnCommand( self.commands.setRolloffFactor, lambda data: self.setRolloffFactor( data[ "rolloffFactor" ] ) )
		self.setOnCommand( self.commands.setDistanceModel, lambda data: self.setDistanceModel( data[ "distanceModel" ] ) )
		self.setOnCommand( self.commands.setDirectionalCone, lambda data: self.setDirectionalCone( data[ "cone" ] ) )

	@property
	def refDistance ( self ) -> float:
		"""
		:return: distance at which the attenuation starts
		"""
		return self._refDistance

	@property
	def maxDistance ( self ) -> float:
		"""
		:return: distance after which the volume stops decreasing ( linear model: silent )
		"""
		return self._maxDistance

	@property
	def rolloffFactor ( self ) -> float:
		"""
		:return: attenuation speed
		"""
		return self._rolloffFactor

	@property
	def distanceModel ( self ) -> str:
		"""
		:return: one of distanceModels
		"""
		return self._distanceModel

	@property
	def cone ( self ) -> dict:
		"""
		:return: `{ innerAngle, outerAngle, outerGain }`, copy
		"""
		return { **self._cone }

	@property
	def helperVisible ( self ) -> bool:
		"""
		:return: local, not synced
		"""
		return self._helperVisible

	def setRefDistance ( self, refDistance: float, sync: bool=False ) -> None:
		"""
		:param refDistance: distance at which the attenuation starts
		:param sync: send the command to the other peers
		"""
		self._refDistance = toPlain( refDistance )

		self.onChange( self.commands.setRefDistance, { "refDistance": self.refDistance } )

		if sync is True:
			self.output( self.commands.setRefDistance, { "refDistance": self.refDistance } )

	def setMaxDistance ( self, maxDistance: float, sync: bool=False ) -> None:
		"""
		:param maxDistance: distance after which the volume stops decreasing
		:param sync: send the command to the other peers
		"""
		self._maxDistance = toPlain( maxDistance )

		self.onChange( self.commands.setMaxDistance, { "maxDistance": self.maxDistance } )

		if sync is True:
			self.output( self.commands.setMaxDistance, { "maxDistance": self.maxDistance } )

	def setRolloffFactor ( self, rolloffFactor: float, sync: bool=False ) -> None:
		"""
		:param rolloffFactor: attenuation speed
		:param sync: send the command to the other peers
		"""
		self._rolloffFactor = toPlain( rolloffFactor )

		self.onChange( self.commands.setRolloffFactor, { "rolloffFactor": self.rolloffFactor } )

		if sync is True:
			self.output( self.commands.setRolloffFactor, { "rolloffFactor": self.rolloffFactor } )

	def setDistanceModel ( self, distanceModel: str, sync: bool=False ) -> None:
		"""
		Unknown models are ignored with a warning.

		:param distanceModel: one of distanceModels
		:param sync: send the command to the other peers
		"""
		if distanceModel not in self.distanceModels:
			logger.warning( f"PositionalAudioModule - { self.UUID } - unknown distance model { distanceModel }" )
			return

		self._distanceModel = distanceModel

		self.onChange( self.commands.setDistanceModel, { "distanceModel": self.distanceModel } )

		if sync is True:
			self.output( self.commands.setDistanceModel, { "distanceModel": self.distanceModel } )

	def setDirectionalCone ( self, cone: dict, sync: bool=False ) -> None:
		"""
		:param cone: `{ innerAngle?, outerAngle?, outerGain? }`, missing fields are unchanged
		:param sync: send the command to the other peers
		"""
		self._cone = { **self._cone, **toPlain( cone ) }

		self.onChange( self.commands.setDirectionalCone, { "cone": self.cone } )

		if sync is True:
			self.output( self.commands.setDirectionalCone, { "cone": self.cone } )

	def showHelper ( self, visible: bool ) -> None:
		"""
		Local only: notifies changes.showHelper, never sent.

		:param visible: show the cone helper or not
		"""
		self._helperVisible = visible

		self.onChange( self.changes.showHelper, { "visible": visible } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"refDistance": self.refDistance,
			"maxDistance": self.maxDistance,
			"rolloffFactor": self.rolloffFactor,
			"distanceModel": self.distanceModel,
			"cone": self.cone
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "refDistance" in state:
			self.setRefDistance( state[ "refDistance" ] )
		if "maxDistance" in state:
			self.setMaxDistance( state[ "maxDistance" ] )
		if "rolloffFactor" in state:
			self.setRolloffFactor( state[ "rolloffFactor" ] )
		if "distanceModel" in state:
			self.setDistanceModel( state[ "distanceModel" ] )
		if "cone" in state:
			self.setDirectionalCone( state[ "cone" ] )


ModuleTypes.register( PositionalAudioModule )
