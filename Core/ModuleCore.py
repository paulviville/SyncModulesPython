import logging
from typing import Callable

from .utils import newUUID, now

logger = logging.getLogger( "SyncModules" )


class ModuleCore:
	"""
	Base class of every synchronized module.

	A module holds a piece of shared state. Each change is a method `( value, sync=False )`:
	it updates the state, calls the change callbacks ( onChange ), and if sync is True sends the
	matching command ( output ). Received commands ( input ) call the same method with sync=False,
	so a remote change never gets sent back.

	Payload, the message exchanged between peers for one module:
	`{ "moduleUUID": str, "timestamp": ms, "command": str, "data": dict }`

	Subclasses:

	- set `type` and extend `commands` ( `class commands ( Parent.commands )` ),
	- register command handlers in the constructor with setOnCommand,
	- extend getState / setState calling super, guard every field with `if "field" in state`,
	- extend delete calling `super( ).delete( sync )` last,
	- call `ModuleTypes.register( Class )` after the class.

	See Core/TemplateModule.py.
	"""

	type = "ModuleCore"

	class commands:
		any = "ANY" ### change name: callbacks registered with it are called on every change
		setState = "SET_STATE"
		setLabel = "SET_LABEL"
		setLock = "SET_LOCK"
		addTag = "ADD_TAG"
		removeTag = "REMOVE_TAG"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		self._UUID = UUID if UUID is not None else newUUID( )
		self._label = label if label is not None else self.type
		self._lock = False
		self._tags = { } ### tag -> None, a set in insertion order, compared as a set

		self._outputFn = None
		self._commandCallbacks = { } ### command -> [ callback( data ) ]
		self._changeCallbacks = { } ### change -> [ callback( data, change ) ]

		self._registry = None

		self.setOnCommand( self.commands.setState, lambda state: self.setState( state ) )
		self.setOnCommand( self.commands.setLabel, lambda data: self.setLabel( data[ "label" ] ) )
		self.setOnCommand( self.commands.setLock, lambda data: self.setLock( data[ "lock" ] ) )
		self.setOnCommand( self.commands.addTag, lambda data: self.addTag( ( data or { } ).get( "tag" ) ) )
		self.setOnCommand( self.commands.removeTag, lambda data: self.removeTag( ( data or { } ).get( "tag" ) ) )

	@property
	def UUID ( self ) -> str:
		return self._UUID

	@property
	def registry ( self ):
		"""
		:return: ModulesRegistry holding the module, None if none
		"""
		return self._registry

	def setOutputFn ( self, outputFn: Callable ) -> None:
		"""
		:param outputFn: function( payload ), sends payloads to the network
		"""
		self._outputFn = outputFn

	def setRegistry ( self, registry ) -> None:
		"""
		:param registry: ModulesRegistry holding the module
		"""
		self._registry = registry

	def input ( self, payload: dict ) -> None:
		"""
		Applies a received payload. A failing handler is logged, never raised:
		one malformed message must not take down a client.

		:param payload: see the class documentation
		"""
		command, data = self.decode( payload )

		try:
			self.onCommand( command, data )
		except Exception:
			logger.exception( f"{ self.type } - { self._UUID } - { command } failed" )

	def output ( self, command: str, data: dict ) -> None:
		"""
		Sends a command.

		:param command: one of commands
		:param data: command dependent
		"""
		if self._outputFn is not None:
			self._outputFn( self.encode( command, data ) )

	### placeholders
	def decode ( self, payload: dict ) -> tuple:
		"""
		:param payload: see the class documentation
		:return: ( command, data )
		"""
		### data -> commandDataDecoder( command, data )
		return payload.get( "command" ), payload.get( "data" )

	def encode ( self, command: str, data: dict ) -> dict:
		"""
		:param command: one of commands
		:param data: command dependent
		:return: payload
		"""
		payload = {
			"moduleUUID": self._UUID,
			"timestamp": now( ),
			"command": command,
			"data": data
		}
		### data -> commandDataEncoder( command, data )
		return payload
	###

	def setOnCommand ( self, command: str, callback: Callable ) -> Callable:
		"""
		Adds a handler for a received command.

		:param command: one of commands
		:param callback: function( data )
		:return: unsubscribe function, removes this subscription only, safe to call twice
		"""
		return self._subscribe( self._commandCallbacks, command, callback )

	def removeOnCommand ( self, command: str, callback: Callable ) -> bool:
		"""
		Removes one subscription of callback for command.

		:param command: one of commands
		:param callback: function given to setOnCommand
		:return: True if a subscription was removed
		"""
		return self._unsubscribe( self._commandCallbacks, command, callback )

	def onCommand ( self, command: str, data: dict ) -> None:
		"""
		Calls the handlers of a received command.

		:param command: one of commands
		:param data: command dependent
		"""
		if command not in self._commandCallbacks:
			logger.warning( f"{ self.type } - { self._UUID } - has no handler for { command }" )
			return

		for callback in self._commandCallbacks[ command ][ : ]:
			callback( data )

	def setOnChange ( self, change: str, callback: Callable ) -> Callable:
		"""
		Adds a callback for a local change, synced or not. Use commands.any to get every change.

		:param change: one of commands, or of changes for the modules that have some
		:param callback: function( data, change ), data has the same shape as the command data
		:return: unsubscribe function, removes this subscription only, safe to call twice
		"""
		return self._subscribe( self._changeCallbacks, change, callback )

	def removeOnChange ( self, change: str, callback: Callable ) -> bool:
		"""
		Removes one subscription of callback for change.

		:param change: one of commands
		:param callback: function given to setOnChange
		:return: True if a subscription was removed
		"""
		return self._unsubscribe( self._changeCallbacks, change, callback )

	def onChange ( self, change: str, data: dict ) -> None:
		"""
		Calls the callbacks of change, then the commands.any callbacks.

		:param change: one of commands
		:param data: same shape as the command data
		"""
		for callback in self._changeCallbacks.get( change, [ ] )[ : ]:
			callback( data, change )

		if change != self.commands.any:
			for callback in self._changeCallbacks.get( self.commands.any, [ ] )[ : ]:
				callback( data, change )

	@property
	def label ( self ) -> str:
		return self._label

	def setLabel ( self, label: str, sync: bool=False ) -> None:
		"""
		:param label: display name
		:param sync: send the command to the other peers
		"""
		self._label = label

		self.onChange( self.commands.setLabel, { "label": self.label } )

		if sync is True:
			self.output( self.commands.setLabel, { "label": self.label } )

	@property
	def lock ( self ) -> bool:
		return self._lock

	def setLock ( self, lock: bool, sync: bool=False ) -> None:
		"""
		Lock flag, synced like any property. Advisory: a locked module still accepts changes,
		the application decides what locked means ( not pickable, read only ... ).

		:param lock: locked or not
		:param sync: send the command to the other peers
		"""
		self._lock = bool( lock )

		self.onChange( self.commands.setLock, { "lock": self.lock } )

		if sync is True:
			self.output( self.commands.setLock, { "lock": self.lock } )

	@property
	def tags ( self ) -> list:
		"""
		Tags, a copy in insertion order. The order is not part of the contract: compare as a set.
		"""
		return [ *self._tags ]

	def hasTag ( self, tag: str ) -> bool:
		"""
		:param tag: tag
		:return: True if the module has the tag
		"""
		return tag in self._tags

	def addTag ( self, tag: str, sync: bool=False ) -> None:
		"""
		Adds a tag. No-op ( no onChange, no output ) if the tag is already there.
		A tag that is not a string is ignored with a warning.

		:param tag: tag
		:param sync: send the command to the other peers
		"""
		if not isinstance( tag, str ):
			logger.warning( f"{ self.type } - { self._UUID } - addTag ignored, tag is not a string: { tag !r}" )
			return
		if tag in self._tags:
			return

		self._tags[ tag ] = None

		self.onChange( self.commands.addTag, { "tag": tag } )

		if sync is True:
			self.output( self.commands.addTag, { "tag": tag } )

	def removeTag ( self, tag: str, sync: bool=False ) -> None:
		"""
		Removes a tag. No-op ( no onChange, no output ) if the tag is missing.
		A tag that is not a string is ignored with a warning.

		:param tag: tag
		:param sync: send the command to the other peers
		"""
		if not isinstance( tag, str ):
			logger.warning( f"{ self.type } - { self._UUID } - removeTag ignored, tag is not a string: { tag !r}" )
			return
		if tag not in self._tags:
			return

		del self._tags[ tag ]

		self.onChange( self.commands.removeTag, { "tag": tag } )

		if sync is True:
			self.output( self.commands.removeTag, { "tag": tag } )

	def getState ( self ) -> dict:
		"""
		Full state, extend in children: `{ **super( ).getState( ), "myField": self.myField }`.

		:return: state, plain values only
		"""
		state = {
			"label": self._label,
			"lock": self._lock
		}
		### only when not empty: states without tags stay as before
		if self._tags:
			state[ "tags" ] = [ *self._tags ]
		return state

	def setState ( self, state: dict ) -> None:
		"""
		Applies a state, extend in children calling `super( ).setState( state )` first.
		Fields can be missing ( states from older peers ): only those present are applied.

		:param state: same shape as getState
		"""
		if "label" in state:
			self.setLabel( state[ "label" ] )
		if "lock" in state:
			self.setLock( state[ "lock" ] )
		if "tags" in state:
			### replaces the set, one onChange per change; not a list clears it
			tags = state[ "tags" ] if isinstance( state[ "tags" ], list ) else [ ]
			for tag in [ tag for tag in self.tags if tag not in tags ]:
				self.removeTag( tag )
			for tag in tags:
				self.addTag( tag )

	def outputState ( self ) -> dict:
		"""
		SET_STATE payload of the full state, for peers joining late. Not sent by this method.

		:return: payload
		"""
		return self.encode( self.commands.setState, self.getState( ) )

	def delete ( self, sync: bool=False ) -> None:
		"""
		Called by the registry when the module is removed. Extend in children calling
		`super( ).delete( sync )` last: it clears the change callbacks, so that an application
		still holding the module is not called anymore.

		:param sync: True when the removal is local and synced, False when received
		"""
		self._changeCallbacks.clear( )

	def _subscribe ( self, callbacksMap: dict, key: str, callback: Callable ) -> Callable:
		"""
		:param callbacksMap: key -> [ callback ]
		:param key: command or change
		:param callback: function to add
		:return: unsubscribe function
		"""
		callbacksMap.setdefault( key, [ ] ).append( callback )
		subscribed = True

		def unsubscribe ( ) -> None:
			nonlocal subscribed
			if subscribed:
				subscribed = False
				self._unsubscribe( callbacksMap, key, callback )

		return unsubscribe

	def _unsubscribe ( self, callbacksMap: dict, key: str, callback: Callable ) -> bool:
		"""
		Removes the first subscription of callback, and the key once empty.

		:param callbacksMap: key -> [ callback ]
		:param key: command or change
		:param callback: function to remove
		:return: True if a subscription was removed
		"""
		callbacks = callbacksMap.get( key, [ ] )
		if callback not in callbacks:
			return False

		callbacks.remove( callback )
		if len( callbacks ) == 0:
			del callbacksMap[ key ]
		return True
