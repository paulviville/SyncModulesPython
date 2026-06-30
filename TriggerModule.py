from .Core.ModuleCore import ModuleCore

class TriggerModule ( ModuleCore ):
	_type = "TriggerModule"
	class commands ( ModuleCore.commands ):
		trigger = "TRIGGER"

	def __init__( self, UUID ):
		super( ).__init__( UUID )

		self.setOnCommand( self.commands.updateTransform, self.updateTransform )

	def onUpdateTrigger ( self, data ):
		self.trigger( )

	def trigger ( self, sync=False ):

        self.onChange( self.commands.trigger, { } )

		if sync is True:
			self.output( self.commands.updateTransform, { "transform": self.transform } )