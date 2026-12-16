from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes


class TriggerModule ( ModuleCore ):
	"""
	Stateless event: every peer is notified when it is triggered.
	"""

	type = "TriggerModule"

	class commands ( ModuleCore.commands ):
		trigger = "TRIGGER"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self.setOnCommand( self.commands.trigger, lambda data: self.trigger( ) )

	def trigger ( self, sync: bool=False ) -> None:
		"""
		Note: sync is the only parameter.

		:param sync: send the command to the other peers
		"""
		self.onChange( self.commands.trigger, { } )

		if sync is True:
			self.output( self.commands.trigger, { } )


ModuleTypes.register( TriggerModule )
