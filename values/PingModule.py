from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import newUUID, now


class PingModule ( ModuleCore ):
	"""
	Round trip measure between the peers sharing the module.

	Each instance has its own localUUID ( not synchronized ). ping( True ) sends PING; every peer
	receiving it answers PONG with the ping data plus its pongTime and localUUID. The pinger stores
	the round trip ( now - pingTime, its own clock ) of each ponger in pongs.
	The server copy of the module answers too: its pong is the round trip to the server.

	Ping data: `{ pingTime: ms, pinger: localUUID }`.
	Pong data: the ping data and `{ pongTime: ms, ponger: localUUID }`.
	"""

	type = "PingModule"

	class commands ( ModuleCore.commands ):
		ping = "PING"
		pong = "PONG"

	class changes:
		### local changes, not commands: notified with setOnChange, never sent
		pongReceived = "PONG_RECEIVED" ### data { ponger, roundTrip }, for this instance's pings only

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._localUUID = newUUID( ) ### identifies this instance, not synchronized
		self._pongs = { } ### ponger localUUID -> round trip ( ms )

		### answering is the point of a ping: the received ping is answered synced
		self.setOnCommand( self.commands.ping, lambda data: self.pong( data, True ) )
		self.setOnCommand( self.commands.pong, self._receivePong )

	@property
	def localUUID ( self ) -> str:
		"""
		:return: UUID of this instance, different on every peer
		"""
		return self._localUUID

	@property
	def pongs ( self ) -> dict:
		"""
		:return: ponger localUUID -> last round trip ( ms ), copy
		"""
		return { **self._pongs }

	def ping ( self, sync: bool=False ) -> None:
		"""
		Sends a ping stamped with this instance's clock and localUUID.

		:param sync: send the command to the other peers
		"""
		pingData = { "pingTime": now( ), "pinger": self._localUUID }

		self.onChange( self.commands.ping, pingData )

		if sync is True:
			self.output( self.commands.ping, pingData )

	def pong ( self, pingData: dict, sync: bool=False ) -> None:
		"""
		Answers a ping: its data, plus this instance's clock and localUUID.

		:param pingData: `{ pingTime, pinger }`
		:param sync: send the command to the other peers
		"""
		pongData = {
			"pingTime": pingData[ "pingTime" ],
			"pinger": pingData[ "pinger" ],
			"pongTime": now( ),
			"ponger": self._localUUID
		}

		self.onChange( self.commands.pong, pongData )

		if sync is True:
			self.output( self.commands.pong, pongData )

	def clearPongs ( self ) -> None:
		"""
		Forgets the stored round trips ( local ).
		"""
		self._pongs.clear( )

	def _receivePong ( self, pongData: dict ) -> None:
		"""
		Stores the round trip when the pong answers this instance's ping, ignores the others.

		:param pongData: `{ pingTime, pinger, pongTime, ponger }`
		"""
		pingTime = pongData.get( "pingTime" )
		ponger = pongData.get( "ponger" )
		if pongData.get( "pinger" ) != self._localUUID or ponger is None or not isinstance( pingTime, ( int, float ) ):
			return

		roundTrip = now( ) - pingTime
		self._pongs[ ponger ] = roundTrip

		self.onChange( self.changes.pongReceived, { "ponger": ponger, "roundTrip": roundTrip } )


ModuleTypes.register( PingModule )
