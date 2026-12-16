from ..Core.ModuleCore import ModuleCore
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import orDefault, toPlain, truthy

_MISSING = object( ) ### parent absent from the bone ( JS undefined: no key in JSON )


class SkeletonModule ( ModuleCore ):
	"""
	Bone hierarchy and bone transforms.

	Bone: `{ UUID, parent }`. Bone transform: `{ UUID, transform: { translation: [ x, y, z ],
	rotation: [ i, j, k, w ], scale: [ x, y, z ] } }`.
	Legacy, kept for compatibility.
	"""

	type = "SkeletonModule"

	class commands ( ModuleCore.commands ):
		setBones = "SET_BONES"
		setTransforms = "SET_TRANSFORMS"

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._parents = { } ### bone UUID -> parent UUID, also the set of bones in order
		self._transforms = { } ### bone UUID -> transform

		self.setOnCommand( self.commands.setBones, lambda data: self.setBones( data[ "bones" ] ) )
		self.setOnCommand( self.commands.setTransforms, lambda data: self.setTransforms( data[ "boneTransforms" ] ) )

	@property
	def bones ( self ) -> list:
		"""
		:return: `[ { UUID, parent } ]`, parent is left out when it was not given
		"""
		bones = [ ]
		for UUID, parent in self._parents.items( ):
			bone = { "UUID": UUID }
			if parent is not _MISSING:
				bone[ "parent" ] = parent
			bones.append( bone )
		return bones

	@property
	def transforms ( self ) -> list:
		"""
		:return: every bone transform, copies
		"""
		return self.boneTransforms( )

	def boneTransforms ( self, boneUUIDs: list=None ) -> list:
		"""
		:param boneUUIDs: bones to get, every bone if None
		:return: `[ { UUID, transform } ]`, copies
		:raises KeyError: for an unknown bone
		"""
		if boneUUIDs is None:
			boneUUIDs = [ *self._transforms ]

		return [ { "UUID": UUID, "transform": toPlain( self._transforms[ UUID ] ) } for UUID in boneUUIDs ]

	def setBones ( self, bones: list, sync: bool=False ) -> None:
		"""
		Adds bones, or resets them: their transform goes back to identity.

		:param bones: `[ { UUID, parent } ]`
		:param sync: send the command to the other peers
		"""
		for bone in bones:
			UUID = bone[ "UUID" ]
			self._parents[ UUID ] = bone.get( "parent", _MISSING )
			self._transforms[ UUID ] = {
				"translation": [ 0, 0, 0 ],
				"rotation": [ 0, 0, 0, 1 ],
				"scale": [ 1, 1, 1 ]
			}

		self.onChange( self.commands.setBones, { "bones": self.bones } )

		if sync is True:
			self.output( self.commands.setBones, { "bones": self.bones } )

	def setTransforms ( self, boneTransforms: list, sync: bool=False ) -> None:
		"""
		Unknown bones are ignored. Missing or falsy components become 0 ( translation, rotation )
		or 1 ( scale ).

		:param boneTransforms: `[ { UUID, transform } ]`, transform fields are optional
		:param sync: send the command to the other peers
		"""
		updatedUUIDs = [ ]

		for boneTransform in boneTransforms:
			UUID = boneTransform[ "UUID" ]
			transform = boneTransform[ "transform" ]
			current = self._transforms.get( UUID )
			if current is None:
				continue

			updatedUUIDs.append( UUID )
			for name, default in ( ( "translation", 0 ), ( "rotation", 0 ), ( "scale", 1 ) ):
				if truthy( transform.get( name ) ):
					values = toPlain( list( transform[ name ] ) )
					current[ name ] = [ orDefault( values, i, default ) for i in range( len( current[ name ] ) ) ]

		self.onChange( self.commands.setTransforms, { "boneTransforms": self.boneTransforms( updatedUUIDs ) } )

		if sync is True:
			self.output( self.commands.setTransforms, { "boneTransforms": self.boneTransforms( updatedUUIDs ) } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"bones": self.bones,
			"boneTransforms": self.transforms
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "bones" in state:
			self.setBones( state[ "bones" ] )
		if "boneTransforms" in state:
			self.setTransforms( state[ "boneTransforms" ] )


ModuleTypes.register( SkeletonModule )
