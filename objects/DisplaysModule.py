from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from .TransformModule import TransformModule


class DisplaysModule ( TransformModule ):
	"""
	Set of physical displays ( screens, walls ) and their view / projection matrices.

	Display: `{ label, UUID, corners: 4 vec3, matrices?: { view?, projection? } }`.
	Matrices are flat lists of 16 numbers, column by column like three.js: numpy and Blender
	matrices have to be transposed and flattened first ( numpy: `matrix.T.ravel( )` ).

	Corners order::

		2 ------- 3
		| Corners |
		0 ------- 1
	"""

	type = "DisplaysModule"

	class commands ( TransformModule.commands ):
		addDisplay = "ADD_DISPLAY"
		setMatrices = "SET_MATRICES"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._displays = { } ### UUID -> display

		self.setOnCommand( self.commands.addDisplay, lambda data: self.addDisplay( data[ "display" ] ) )
		self.setOnCommand( self.commands.setMatrices, lambda data: self.setMatrices( data[ "matrices" ] ) )

	@property
	def displays ( self ) -> list:
		"""
		:return: displays, deep copies
		"""
		return [ toPlain( display ) for display in self._displays.values( ) ]

	def addDisplay ( self, display: dict, sync: bool=False ) -> None:
		"""
		Adds a display, or replaces the one with that UUID. Matrices are set with setMatrices.

		:param display: `{ label?, UUID, corners }`
		:param sync: send the command to the other peers
		"""
		UUID = display[ "UUID" ]
		added = {
			"label": display.get( "label" ) or UUID,
			"UUID": UUID,
			"corners": [ toPlain( list( corner ) ) for corner in display[ "corners" ] ]
		}

		self._displays[ UUID ] = added

		self.onChange( self.commands.addDisplay, { "display": toPlain( added ) } )

		if sync is True:
			self.output( self.commands.addDisplay, { "display": toPlain( added ) } )

	def setMatrices ( self, matrices: dict, sync: bool=False ) -> None:
		"""
		:param matrices: `{ UUID, view?, projection? }`, display UUID and its matrices, missing ones
			are unchanged, ignored if the display is unknown
		:param sync: send the command to the other peers
		"""
		display = self._displays.get( matrices[ "UUID" ] )
		if display is None:
			return

		changed = {
			name: toPlain( list( matrices[ name ] ) )
			for name in ( "view", "projection" ) if matrices.get( name ) is not None
		}
		display[ "matrices" ] = { **display.get( "matrices", { } ), **changed }

		self.onChange( self.commands.setMatrices, { "matrices": { "UUID": display[ "UUID" ], **toPlain( changed ) } } )

		if sync is True:
			self.output( self.commands.setMatrices, { "matrices": { "UUID": display[ "UUID" ], **toPlain( changed ) } } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"displays": self.displays
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		for display in state.get( "displays", [ ] ):
			self.addDisplay( display )
			if display.get( "matrices" ) is not None:
				self.setMatrices( { **display[ "matrices" ], "UUID": display[ "UUID" ] } )


ModuleTypes.register( DisplaysModule )
