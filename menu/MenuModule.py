from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes


class MenuModule ( ModuleCore ):
	"""
	Ordered list of attached module UUIDs ( menu items: primitives from menu/ or other MenuModules as submenus ).
	The module does not check the attached types: views skip types they do not support.
	Dangling UUIDs are not handled ( see the JS TODO ): views must skip unknown UUIDs.
	"""

	type = "MenuModule"

	class commands ( ModuleCore.commands ):
		attachModules = "ATTACH_MODULES"
		detachModules = "DETACH_MODULES"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._modules = [ ] ## ordered attached UUIDs

		self.setOnCommand( self.commands.attachModules, lambda data: self.attachModules( data[ "UUIDs" ] ) )
		self.setOnCommand( self.commands.detachModules, lambda data: self.detachModules( data[ "UUIDs" ] ) )

	@property
	def modules ( self ) -> list:
		"""
		:returns: attached UUIDs copy, in order
		"""
		return self._modules[ : ]

	def attachModules ( self, UUIDs: list, sync: bool=False ) -> None:
		"""
		Appends UUIDs; already attached UUIDs and this menu's own UUID are ignored ( not moved ).

		:param UUIDs: module UUIDs
		:param sync: send the command to the other peers
		"""
		added = [ ]
		for UUID in UUIDs:
			if UUID != self.UUID and UUID not in self._modules and UUID not in added:
				added.append( UUID )
		if len( added ) == 0:
			return

		self._modules.extend( added )
		self.onChange( self.commands.attachModules, { "UUIDs": added[ : ] } )

		if sync is True:
			self.output( self.commands.attachModules, { "UUIDs": added[ : ] } )

	def detachModules ( self, UUIDs: list, sync: bool=False ) -> None:
		"""
		:param UUIDs: module UUIDs, unknown ones are ignored
		:param sync: send the command to the other peers
		"""
		removed = [ ]
		for UUID in UUIDs:
			if UUID in self._modules and UUID not in removed:
				removed.append( UUID )
		if len( removed ) == 0:
			return

		self._modules = [ UUID for UUID in self._modules if UUID not in removed ]
		self.onChange( self.commands.detachModules, { "UUIDs": removed[ : ] } )

		if sync is True:
			self.output( self.commands.detachModules, { "UUIDs": removed[ : ] } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"modules": self.modules
		}

	def setState ( self, state: dict ) -> None:
		"""
		Replaces the attached list.
		"""
		super( ).setState( state )
		if "modules" in state:
			self.detachModules( self.modules )
			self.attachModules( state[ "modules" ] )


ModuleTypes.register( MenuModule )
