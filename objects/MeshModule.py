from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from .ObjectModule import ObjectModule


class MeshModule ( ObjectModule ):
	"""
	Mesh data ( WIP format ) placed in the scene graph.
	"""

	type = "MeshModule"

	class commands ( ObjectModule.commands ):
		setData = "SET_DATA"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._data = None

		self.setOnCommand( self.commands.setData, lambda data: self.setData( data.get( "data" ) ) )

	@property
	def data ( self ):
		"""
		:return: mesh data, not copied, None if unset
		"""
		return self._data

	def setData ( self, data, sync: bool=False ) -> None:
		"""
		:param data: mesh data, numpy arrays are converted to lists, None to unset
		:param sync: send the command to the other peers
		"""
		self._data = toPlain( data )

		self.onChange( self.commands.setData, { "data": self.data } )

		if sync is True:
			self.output( self.commands.setData, self._dataField( ) )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			**self._dataField( )
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "data" in state:
			self.setData( state[ "data" ] )

	def _dataField ( self ) -> dict:
		"""
		:return: `{ data }`, empty if unset: peers would take null for mesh data
		"""
		return { "data": self._data } if self._data is not None else { }


ModuleTypes.register( MeshModule )
