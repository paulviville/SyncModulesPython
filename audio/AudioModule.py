import math

from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import now, toPlain
from ..objects.ObjectModule import ObjectModule


class AudioModule ( ObjectModule ):
	"""
	Audio file played by every peer, placed in the scene graph ( not spatialized ).

	Playback is shared as a starting point, not as a stream: a playing track holds the position
	`offset` it had at the sender time `startTime`, and every peer ( late joiners included ) computes
	the current position from its own clock: offset + ( now - startTime ), modulo the duration when
	looping. Peers clocks are not synchronized: positions differ by the clock offsets.

	Audio data, sent as a whole: `{ name, type: mime type, data: data URL, duration?: seconds }`.
	Without duration a non looping track never ends.

	Playback: `{ playing, offset: seconds, startTime: ms }`, offset is the position at startTime when
	playing, the paused position otherwise. startTime is None when not playing.
	"""

	type = "AudioModule"

	class commands ( ObjectModule.commands ):
		setData = "SET_DATA"
		setLoop = "SET_LOOP"
		setVolume = "SET_VOLUME"
		play = "PLAY" ### data: playback, also sent by pause and stop

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._data = None
		self._loop = False
		self._volume = 1
		self._playback = { "playing": False, "offset": 0, "startTime": None }

		self.setOnCommand( self.commands.setData, lambda data: self.setData( data.get( "data" ) ) )
		self.setOnCommand( self.commands.setLoop, lambda data: self.setLoop( data[ "loop" ] ) )
		self.setOnCommand( self.commands.setVolume, lambda data: self.setVolume( data[ "volume" ] ) )
		self.setOnCommand( self.commands.play, lambda data: self.setPlayback( data ) )

	@property
	def data ( self ) -> dict:
		"""
		:return: audio data, not copied, None if unset
		"""
		return self._data

	@property
	def loop ( self ) -> bool:
		return self._loop

	@property
	def volume ( self ) -> float:
		"""
		:return: gain, 1: file volume
		"""
		return self._volume

	@property
	def playback ( self ) -> dict:
		"""
		:return: `{ playing, offset, startTime }`, copy
		"""
		return { **self._playback }

	@property
	def playing ( self ) -> bool:
		"""
		:return: True from play until pause / stop, even once a non looping track ended
		"""
		return self._playback[ "playing" ]

	@property
	def duration ( self ) -> float:
		"""
		:return: seconds, infinity if unknown
		"""
		duration = self._data.get( "duration" ) if self._data is not None else None
		return duration if duration is not None else math.inf

	@property
	def ended ( self ) -> bool:
		"""
		:return: True if playing and past the end of a non looping track
		"""
		return self.playing and not self.loop and self._elapsed( ) >= self.duration

	@property
	def currentTime ( self ) -> float:
		"""
		Position in the track now, by this peer clock.

		:return: seconds, from 0 to duration
		"""
		elapsed = self._elapsed( )
		duration = self.duration
		if not math.isfinite( duration ) or duration <= 0:
			return elapsed

		return elapsed % duration if self.loop else min( elapsed, duration )

	def setData ( self, data: dict, sync: bool=False ) -> None:
		"""
		New file. A local change ( sync ) stops the playback first.

		:param data: `{ name, type, data, duration? }`, None to unset
		:param sync: send the command to the other peers
		"""
		if sync is True and ( self.playing or self._playback[ "offset" ] != 0 ):
			self.stop( True )

		self._data = toPlain( data )

		self.onChange( self.commands.setData, { "data": self.data } )

		if sync is True:
			self.output( self.commands.setData, self._dataField( ) )

	def setLoop ( self, loop: bool, sync: bool=False ) -> None:
		"""
		A local change ( sync ) while playing first restarts the playback from the current position,
		so that the position computed with the new loop value does not jump.

		:param loop: loop or not
		:param sync: send the command to the other peers
		"""
		if sync is True and self.playing:
			self.setPlayback( { "playing": True, "offset": self.currentTime, "startTime": now( ) }, True )

		self._loop = toPlain( loop )

		self.onChange( self.commands.setLoop, { "loop": self.loop } )

		if sync is True:
			self.output( self.commands.setLoop, { "loop": self.loop } )

	def setVolume ( self, volume: float, sync: bool=False ) -> None:
		"""
		:param volume: gain, 1: file volume
		:param sync: send the command to the other peers
		"""
		self._volume = toPlain( volume )

		self.onChange( self.commands.setVolume, { "volume": self.volume } )

		if sync is True:
			self.output( self.commands.setVolume, { "volume": self.volume } )

	def setPlayback ( self, playback: dict, sync: bool=False ) -> None:
		"""
		Sets the playback as is ( received commands, states ). Use play / stop for local changes.

		:param playback: `{ playing, offset?, startTime? }`, default to 0 and now
		:param sync: send the command to the other peers
		"""
		playback = toPlain( playback )
		playing = bool( playback.get( "playing" ) )
		offset = playback.get( "offset" )
		startTime = playback.get( "startTime" )

		if not playing:
			startTime = None
		elif startTime is None:
			startTime = now( )

		self._playback = {
			"playing": playing,
			"offset": offset if offset is not None else 0,
			"startTime": startTime
		}

		self.onChange( self.commands.play, self.playback )

		if sync is True:
			self.output( self.commands.play, self.playback )

	def play ( self, playing: bool=True, sync: bool=False ) -> None:
		"""
		play( True ): plays from the current position, from the start once a non looping track ended.
		play( False ): pauses at the current position.

		:param playing: play or pause
		:param sync: send the command to the other peers
		"""
		if not playing:
			self.setPlayback( { "playing": False, "offset": self.currentTime }, sync )
			return

		ended = self.ended
		if self.playing and not ended:
			return

		offset = self.currentTime
		if ended or offset >= self.duration:
			offset = 0
		self.setPlayback( { "playing": True, "offset": offset, "startTime": now( ) }, sync )

	def stop ( self, sync: bool=False ) -> None:
		"""
		Pauses at the start: play( False ) with offset 0.

		:param sync: send the command to the other peers
		"""
		self.setPlayback( { "playing": False, "offset": 0 }, sync )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			**self._dataField( ),
			"loop": self.loop,
			"volume": self.volume,
			"playback": self.playback
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "data" in state:
			self.setData( state[ "data" ] )
		if "loop" in state:
			self.setLoop( state[ "loop" ] )
		if "volume" in state:
			self.setVolume( state[ "volume" ] )
		if "playback" in state:
			self.setPlayback( state[ "playback" ] )

	def _dataField ( self ) -> dict:
		"""
		:return: `{ data }`, empty if unset: peers would take null for an audio file
		"""
		return { "data": self._data } if self._data is not None else { }

	def _elapsed ( self ) -> float:
		"""
		:return: seconds since the playback offset, by this peer clock, without loop
		"""
		offset = self._playback[ "offset" ]
		if not self.playing:
			return offset
		return offset + max( 0, now( ) - self._playback[ "startTime" ] ) / 1000


ModuleTypes.register( AudioModule )
