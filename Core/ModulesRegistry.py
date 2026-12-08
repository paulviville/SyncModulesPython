from typing import Callable

from .ModuleCore import ModuleCore, logger
from .ModuleTypes import ModuleTypes


class ModulesRegistry ( ModuleCore ):
	"""
	Module holding every module of an instance, itself synchronized under a fixed UUID.

	Creates modules from their type name ( ModuleTypes ), gives them the registry output and
	removes them. Applications listen to the commands.addModule and commands.removeModule changes.
	Only imported types are known: importing the package imports all of them.
	"""

	type = "ModulesRegistry"
	registryUUID = "00000000-0000-0000-0000-000000000000"

	class commands ( ModuleCore.commands ):
		addModule = "ADD_MODULE"
		removeModule = "REMOVE_MODULE"

	def __init__ ( self, outputFn: Callable=None ):
		"""
		:param outputFn: function( payload ), sends the payloads of the registry and of every module
		"""
		super( ).__init__( self.registryUUID )

		self._modules = { self.UUID: self } ### UUID -> module

		self.setOutputFn( outputFn )

		self.setOnCommand( self.commands.addModule, self.onAddModule )
		self.setOnCommand( self.commands.removeModule, self.onRemoveModule )

	def onAddModule ( self, data: dict ) -> None:
		"""
		ADD_MODULE handler.

		:param data: `{ type, UUID, label? }`
		"""
		self.addModule( data[ "type" ], data[ "UUID" ], False, data.get( "label" ) )

	def onRemoveModule ( self, data: dict ) -> None:
		"""
		REMOVE_MODULE handler.

		:param data: `{ UUID }`
		"""
		self.removeModule( data[ "UUID" ] )

	def addModule ( self, type: str, UUID: str=None, sync: bool=False, label: str=None ):
		"""
		Creates a module, or returns the existing one with that UUID.

		:param type: registered module type
		:param UUID: random if omitted
		:param sync: send the command to the other peers
		:param label: type if omitted
		:return: module, None if the type is unknown
		"""
		if UUID in self._modules:
			return self._modules[ UUID ]

		Module = ModuleTypes.get( type )
		if Module is None:
			logger.warning( f"ModulesRegistry.addModule - unknown type { type }" )
			return None

		module = Module( UUID, label )
		module.setOutputFn( self._outputModule )
		module.setRegistry( self )

		self._modules[ module.UUID ] = module

		moduleData = { "type": type, "UUID": module.UUID }
		if label is not None:
			moduleData[ "label" ] = label

		### sent before the callbacks: they can already change the module
		if sync is True:
			self.output( self.commands.addModule, moduleData )

		self.onChange( self.commands.addModule, moduleData )

		return module

	def removeModule ( self, UUID: str, sync: bool=False ) -> None:
		"""
		Removes a module. The commands.removeModule change callbacks run before the module is deleted.

		:param UUID: module to remove, the registry itself is ignored
		:param sync: send the command to the other peers
		"""
		module = self._modules.get( UUID )
		if module is None or module is self:
			return

		self.onChange( self.commands.removeModule, { "UUID": UUID } )

		module.delete( sync )
		self._modules.pop( UUID, None )

		if sync is True:
			self.output( self.commands.removeModule, { "UUID": UUID } )

	@property
	def modules ( self ) -> dict:
		"""
		:return: UUID -> module, the registry included. Do not modify
		"""
		return self._modules

	@property
	def modulesList ( self ) -> list:
		"""
		:return: UUIDs of every module, the registry included
		"""
		return [ *self._modules ]

	def getModule ( self, moduleUUID: str ):
		"""
		:param moduleUUID: module UUID
		:return: module, None if unknown
		"""
		return self._modules.get( moduleUUID )

	def getState ( self ) -> dict:
		"""
		:return: `{ modulesData: [ { UUID, type } ] }`
		"""
		return {
			"modulesData": [
				{ "UUID": UUID, "type": module.type }
				for UUID, module in self._modules.items( ) if module is not self
			]
		}

	def setState ( self, state: dict ) -> None:
		"""
		Adds the modules of the state. Modules absent from the state are kept: joining clients
		send their own registry state, which must not clear the instance.

		:param state: same shape as getState
		"""
		for moduleData in state.get( "modulesData", [ ] ):
			self.addModule( moduleData[ "type" ], moduleData[ "UUID" ] )

	def _outputModule ( self, payload: dict ) -> None:
		"""
		Output of the modules: a later setOutputFn reaches the existing ones.

		:param payload: module payload
		"""
		if self._outputFn is not None:
			self._outputFn( payload )
