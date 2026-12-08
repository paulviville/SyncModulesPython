"""
Template to copy to add a new module.

1. Extend ModuleCore ( or a child of ModuleCore ), set the type, inherit the commands and add yours.
2. In the constructor, add one command handler per command.
3. Write one method per synchronized property: `setX ( self, value, sync=False )`.
   Convention: onChange data and command data have the same shape ( `{ "x": x }` ).
4. Extend getState / setState, always calling super; guard each field with `if "x" in state`
   ( states from older peers may not have it ).
5. Extend delete if the module holds references, calling `super( ).delete( sync )` last.
6. Register the class in ModuleTypes and import the file in __init__.py.
"""

from .ModuleCore import ModuleCore


class TemplateModule ( ModuleCore ):
	"""
	Example module synchronizing one string property. Not registered, only an example.
	"""

	### module type, unique, used on the network to create the module
	type = "TemplateModule"

	### inherit parent commands and add your own, values are sent on the network: never rename
	class commands ( ModuleCore.commands ):
		templateCommand = "TEMPLATE_COMMAND"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		### new properties of the module type
		self._templateProperty = "templateProperty"

		### one handler per new command, calling the method without sync
		self.setOnCommand( self.commands.templateCommand, lambda data: self.templateMethod( data[ "templateProperty" ] ) )

	@property
	def templateProperty ( self ) -> str:
		"""
		:return: when pertinent, a deep copy
		"""
		return self._templateProperty

	def templateMethod ( self, templateProperty: str, sync: bool=False ) -> None:
		"""
		Sets the property.

		:param templateProperty: new value
		:param sync: send the command to the other peers
		"""
		self._templateProperty = templateProperty

		### call the change callbacks for views / gui / local changes
		self.onChange( self.commands.templateCommand, { "templateProperty": self.templateProperty } )

		### if synchronized, output the command and the data
		if sync is True:
			self.output( self.commands.templateCommand, { "templateProperty": self.templateProperty } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"templateProperty": self.templateProperty
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "templateProperty" in state:
			self.templateMethod( state[ "templateProperty" ] )

	def delete ( self, sync: bool=False ) -> None:
		### release what the module holds, then
		super( ).delete( sync )


### register the new type in ModuleTypes
# from .ModuleTypes import ModuleTypes
# ModuleTypes.register( TemplateModule )
### commented to not add the example module in types
