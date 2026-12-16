import math

from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import toPlain
from .ObjectModule import ObjectModule

_MISSING = object( ) ### JS undefined


class DisplaysModule ( ObjectModule ):
	"""
	Set of physical screens ( walls, patches of a large display ) seen from one eye.
	Display clients attach an OCameraModule per screen, by index in the geometries.
	The client with autoCompute dictates the off axis frustums of every attached camera:
	matrices are in the module space, the cameras being its children.

	Geometry: `{ label?, corners: 4 vec3 }` in the module space, corners order::

		2 ------- 3
		| Corners |
		0 ------- 1
	"""

	type = "DisplaysModule"

	class commands ( ObjectModule.commands ):
		setId = "SET_ID"
		setGeometries = "SET_GEOMETRIES"
		setEye = "SET_EYE"
		attachCamera = "ATTACH_CAMERA"
		detachCamera = "DETACH_CAMERA"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._id = ""
		self._geometries = [ ]
		self._eye = [ 0, 0, 1 ] ### vec3, module space
		self._cameras = { } ### geometry index -> OCameraModule UUID

		### local only: True on the client that computes and sends the matrices
		self.autoCompute = False

		self.setOnCommand( self.commands.setId, lambda data: self.setId( data[ "id" ] ) )
		self.setOnCommand( self.commands.setGeometries, lambda data: self.setGeometries( data[ "geometries" ] ) )
		self.setOnCommand( self.commands.setEye, lambda data: self.setEye( data[ "eye" ] ) )
		self.setOnCommand( self.commands.attachCamera,
			lambda data: self.attachCamera( data.get( "index", _MISSING ), data.get( "UUID" ) ) )
		self.setOnCommand( self.commands.detachCamera,
			lambda data: self.detachCamera( data.get( "index", _MISSING ) ) )

	@property
	def id ( self ) -> str:
		"""
		:return: id given to the display clients
		"""
		return self._id

	@property
	def geometries ( self ) -> list:
		"""
		:return: deep copy
		"""
		return [ self._copyGeometry( geometry ) for geometry in self._geometries ]

	@property
	def eye ( self ) -> list:
		"""
		:return: vec3 copy, module space
		"""
		return [ *self._eye ]

	@property
	def cameras ( self ) -> dict:
		"""
		:return: geometry index -> camera UUID, copy. Keys are strings, in index order, as JSON
			object keys of the JS reference
		"""
		return { str( index ): self._cameras[ index ] for index in sorted( self._cameras ) }

	def setId ( self, id, sync: bool=False ) -> None:
		"""
		:param id: converted to a string
		:param sync: send the command to the other peers
		"""
		self._id = _toString( id )

		self.onChange( self.commands.setId, { "id": self.id } )

		if sync is True:
			self.output( self.commands.setId, { "id": self.id } )

	def setGeometries ( self, geometries: list, sync: bool=False ) -> None:
		"""
		Replaces every geometry.

		:param geometries: `[ { label?, corners } ]`, label defaults to `display <i>`
		:param sync: send the command to the other peers
		"""
		self._geometries = [
			self._copyGeometry( {
				"label": geometry.get( "label" ) if geometry.get( "label" ) is not None else f"display { i }",
				"corners": geometry[ "corners" ]
			} )
			for i, geometry in enumerate( geometries )
		]

		self.onChange( self.commands.setGeometries, { "geometries": self.geometries } )

		if sync is True:
			self.output( self.commands.setGeometries, { "geometries": self.geometries } )

		self._autoCompute( )

	def setEye ( self, eye, sync: bool=False ) -> None:
		"""
		:param eye: vec3, module space, missing or None components become 0
		:param sync: send the command to the other peers
		"""
		eye = toPlain( list( eye ) )
		self._eye = [ eye[ i ] if i < len( eye ) and eye[ i ] is not None else 0 for i in range( 3 ) ]

		self.onChange( self.commands.setEye, { "eye": self.eye } )

		if sync is True:
			self.output( self.commands.setEye, { "eye": self.eye } )

		self._autoCompute( )

	def attachCamera ( self, index, cameraUUID: str, sync: bool=False ) -> None:
		"""
		Attaches a camera to the geometry index, as a child. A camera already on that index is
		replaced ( and detached ).

		:param index: geometry index ( camera number of the display client ), a numeric string
			( JSON keys ) is converted, anything else is ignored
		:param cameraUUID: OCameraModule UUID
		:param sync: send the command to the other peers
		"""
		index = self._toIndex( index )
		if index is None:
			return

		previous = self._cameras.get( index )
		if previous is not None and previous != cameraUUID:
			self.removeChildren( [ previous ] )

		self._cameras[ index ] = cameraUUID
		self.addChildren( [ cameraUUID ] )

		self.onChange( self.commands.attachCamera, { "index": index, "UUID": cameraUUID } )

		if sync is True:
			self.output( self.commands.attachCamera, { "index": index, "UUID": cameraUUID } )

		self._autoCompute( )

	def detachCamera ( self, index, sync: bool=False ) -> None:
		"""
		:param index: geometry index, converted like in attachCamera
		:param sync: send the command to the other peers
		"""
		index = self._toIndex( index )
		cameraUUID = self._cameras.get( index )
		if cameraUUID is None:
			return

		del self._cameras[ index ]
		self.removeChildren( [ cameraUUID ] )

		self.onChange( self.commands.detachCamera, { "index": index } )

		if sync is True:
			self.output( self.commands.detachCamera, { "index": index } )

	def computeMatrices ( self, sync: bool=False ) -> None:
		"""
		Computes the off axis frustum of every attached camera from its geometry and the eye, and
		sets the camera matrices. Cameras without geometry, or screens facing away from the eye
		( eye behind or on the screen plane ), are skipped.

		:param sync: send the matrices to the other peers
		"""
		for index, cameraUUID in [ *self._cameras.items( ) ]:
			geometry = self._geometries[ index ] if index < len( self._geometries ) else None
			camera = self.registry.getModule( cameraUUID ) if self.registry is not None else None
			if geometry is None or not hasattr( camera, "updateMatrix" ):
				continue

			settings = camera.camera
			matrices = DisplaysModule.offAxisMatrices( geometry[ "corners" ], self._eye, settings[ "near" ], settings[ "far" ] )
			if matrices is not None:
				camera.updateMatrix( matrices, sync )

	@staticmethod
	def offAxisMatrices ( corners: list, eye: list, near: float, far: float ):
		"""
		Generalized perspective projection ( Kooima ).

		:param corners: 4 vec3: bottom left, bottom right, top left, top right
		:param eye: vec3, same space as the corners
		:param near: near plane
		:param far: far plane
		:return: `{ view, projection }`, column major, None if the eye is behind or on the screen
			plane, or if the corners are degenerate ( no finite result )
		"""
		pa, pb, pc = corners[ 0 ], corners[ 1 ], corners[ 2 ]

		vr = _normalize( _sub( pb, pa ) )
		vu = _normalize( _sub( pc, pa ) )
		vn = _normalize( _cross( vr, vu ) )

		va = _sub( pa, eye )
		vb = _sub( pb, eye )
		vc = _sub( pc, eye )

		distance = -_dot( va, vn )
		if not ( distance > 0 ):
			return None

		scale = near / distance
		l = _dot( vr, va ) * scale
		r = _dot( vr, vb ) * scale
		b = _dot( vu, va ) * scale
		t = _dot( vu, vc ) * scale

		try:
			projection = [
				2 * near / ( r - l ), 0, 0, 0,
				0, 2 * near / ( t - b ), 0, 0,
				( r + l ) / ( r - l ), ( t + b ) / ( t - b ), -( far + near ) / ( far - near ), -1,
				0, 0, -2 * far * near / ( far - near ), 0
			]
		except ZeroDivisionError: ### JS gives Infinity or NaN, rejected below
			return None

		### rows vr, vu, vn, then translation to the eye
		view = [
			vr[ 0 ], vu[ 0 ], vn[ 0 ], 0,
			vr[ 1 ], vu[ 1 ], vn[ 1 ], 0,
			vr[ 2 ], vu[ 2 ], vn[ 2 ], 0,
			-_dot( vr, eye ), -_dot( vu, eye ), -_dot( vn, eye ), 1
		]

		if not all( math.isfinite( value ) for value in [ *view, *projection ] ):
			return None

		return { "view": view, "projection": projection }

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"id": self.id,
			"geometries": self.geometries,
			"eye": self.eye,
			"cameras": self.cameras
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "id" in state:
			self.setId( state[ "id" ] )
		if "geometries" in state:
			self.setGeometries( state[ "geometries" ] )
		if "eye" in state:
			self.setEye( state[ "eye" ] )
		if "cameras" in state:
			cameras = state[ "cameras" ]
			### cameras missing from the state are detached, as for a late joiner
			for index in [ *self._cameras ]:
				if str( index ) not in cameras:
					self.detachCamera( index )
			for index, cameraUUID in cameras.items( ):
				self.attachCamera( index, cameraUUID )

	def _autoCompute ( self ) -> None:
		"""
		Sends the matrices when this client dictates them.
		"""
		if self.autoCompute:
			self.computeMatrices( True )

	@staticmethod
	def _toIndex ( index ):
		"""
		JS `Number( index )` kept when a non negative integer.

		:param index: int, float or numeric string
		:return: geometry index, None if not a non negative integer
		"""
		if index is _MISSING:
			return None
		if index is None:
			number = 0
		elif isinstance( index, bool ):
			number = int( index )
		elif isinstance( index, ( int, float ) ):
			number = index
		elif isinstance( index, str ):
			text = index.strip( )
			try:
				number = float( text ) if text else 0
			except ValueError:
				return None
		else:
			return None

		if isinstance( number, float ):
			if not number.is_integer( ):
				return None
			number = int( number )
		return number if number >= 0 else None

	@staticmethod
	def _copyGeometry ( geometry: dict ) -> dict:
		"""
		:return: deep copy
		"""
		return {
			"label": geometry[ "label" ],
			"corners": [ toPlain( list( corner ) ) for corner in geometry[ "corners" ] ]
		}


def _toString ( value ) -> str:
	"""
	:return: JS template string of a plain value
	"""
	if value is None:
		return "null"
	if isinstance( value, bool ):
		return "true" if value else "false"
	if isinstance( value, float ) and value.is_integer( ):
		return str( int( value ) )
	return str( value )


### vec3 helpers, kept local: SyncModules has no math dependency
def _sub ( a, b ) -> list:
	return [ a[ 0 ] - b[ 0 ], a[ 1 ] - b[ 1 ], a[ 2 ] - b[ 2 ] ]


def _dot ( a, b ) -> float:
	return a[ 0 ] * b[ 0 ] + a[ 1 ] * b[ 1 ] + a[ 2 ] * b[ 2 ]


def _cross ( a, b ) -> list:
	return [
		a[ 1 ] * b[ 2 ] - a[ 2 ] * b[ 1 ],
		a[ 2 ] * b[ 0 ] - a[ 0 ] * b[ 2 ],
		a[ 0 ] * b[ 1 ] - a[ 1 ] * b[ 0 ]
	]


def _normalize ( a ) -> list:
	length = math.hypot( a[ 0 ], a[ 1 ], a[ 2 ] ) or 1
	return [ a[ 0 ] / length, a[ 1 ] / length, a[ 2 ] / length ]


ModuleTypes.register( DisplaysModule )
