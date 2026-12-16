import math

from ..Core.ModuleCore import logger
from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import components
from .ObjectModule import ObjectModule


class AvatarModule ( ObjectModule ):
	"""
	Tracked user ( VR headset and hands ) placed in the scene graph.

	Each role ( head, left, right, chest ) is a child ObjectModule, the "part", assigned with setParts.
	The part transform is the pose of the role: updatePose sets it on every peer and on the server,
	without sending the part transforms, so a whole avatar moves with one command.
	What a part looks like is up to its own children ( primitives, meshes, ... ), placed with an
	offset under the part.

	The chest is not tracked: it follows the head translation, turning only around the vertical axis.

	Pose of a role, in the avatar space: `{ translation: vec3, rotation: quaternion [ x, y, z, w ] }`.
	"""

	type = "AvatarModule"

	class commands ( ObjectModule.commands ):
		setParts = "SET_PARTS"
		setTracked = "SET_TRACKED"
		updatePose = "UPDATE_POSE"

	class roles:
		head = "head"
		left = "left"
		right = "right"
		chest = "chest"

	trackedRoles = ( "head", "left", "right" ) ### roles set by updatePose

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._parts = { "head": None, "left": None, "right": None, "chest": None } ### role -> child UUID or None
		self._tracked = { "head": False, "left": False, "right": False }

		self.setOnCommand( self.commands.setParts, lambda data: self.setParts( data[ "parts" ] ) )
		self.setOnCommand( self.commands.setTracked, lambda data: self.setTracked( data[ "tracked" ] ) )
		self.setOnCommand( self.commands.updatePose, lambda data: self.updatePose( data[ "pose" ] ) )

		### a part removed or moved to another parent loses its role, on every peer
		self.setOnChange( self.commands.removeChildren, lambda data, change: self._releaseParts( data[ "children" ] ) )

	@property
	def parts ( self ) -> dict:
		"""
		:return: role -> child UUID or None, copy
		"""
		return { **self._parts }

	@property
	def tracked ( self ) -> dict:
		"""
		:return: role -> bool, copy
		"""
		return { **self._tracked }

	def getPart ( self, role: str ):
		"""
		:param role: one of roles
		:return: part module of the role, None if none
		"""
		UUID = self._parts.get( role )
		if UUID is None or self.registry is None:
			return None
		return self.registry.getModule( UUID )

	def setParts ( self, parts: dict, sync: bool=False ) -> None:
		"""
		Assigns child modules to roles. A module that is not a child yet is added as a child, locally:
		every peer applies the same command. Unknown roles are ignored with a warning.

		:param parts: role -> module UUID, None to unassign, missing roles are unchanged
		:param sync: send the command to the other peers
		"""
		changed = { }

		for role, UUID in parts.items( ):
			if role not in self._parts:
				logger.warning( f"AvatarModule.setParts - unknown role { role }" )
				continue

			if UUID is not None and UUID not in self._children:
				self.addChildren( [ UUID ] )

			self._parts[ role ] = UUID
			changed[ role ] = UUID

		self.onChange( self.commands.setParts, { "parts": { **changed } } )

		if sync is True:
			self.output( self.commands.setParts, { "parts": changed } )

	def setTracked ( self, tracked: dict, sync: bool=False ) -> None:
		"""
		:param tracked: role -> bool, missing roles are unchanged, unknown roles are ignored
		:param sync: send the command to the other peers
		"""
		changed = { role: bool( value ) for role, value in tracked.items( ) if role in self._tracked }
		self._tracked.update( changed )

		self.onChange( self.commands.setTracked, { "tracked": { **changed } } )

		if sync is True:
			self.output( self.commands.setTracked, { "tracked": changed } )

	def updatePose ( self, pose: dict, sync: bool=False ) -> None:
		"""
		Sets the part transforms ( translation and rotation, scale is kept ) without sending them,
		places the chest from the head and updates the tracked roles ( notified, not sent: every peer
		derives them from the pose ).

		:param pose: role -> `{ translation, rotation }`, None: not tracked, missing roles are unchanged
		:param sync: send the command to the other peers
		"""
		applied = { }

		for role in self.trackedRoles:
			if role not in pose:
				continue

			rolePose = pose[ role ]
			if rolePose is None:
				applied[ role ] = None
				continue

			applied[ role ] = {
				"translation": components( rolePose[ "translation" ], 3 ),
				"rotation": components( rolePose[ "rotation" ], 4 )
			}
			self._updatePart( role, applied[ role ] )

		if applied.get( "head" ) is not None:
			self._updatePart( self.roles.chest, self.chestPose( applied[ "head" ] ) )

		tracked = { role: rolePose is not None for role, rolePose in applied.items( ) }
		if any( self._tracked[ role ] != value for role, value in tracked.items( ) ):
			self.setTracked( tracked )

		self.onChange( self.commands.updatePose, { "pose": applied } )

		if sync is True:
			self.output( self.commands.updatePose, { "pose": applied } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"parts": self.parts,
			"tracked": self.tracked
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "parts" in state:
			self.setParts( state[ "parts" ] )
		if "tracked" in state:
			self.setTracked( state[ "tracked" ] )

	@staticmethod
	def chestPose ( head: dict ) -> dict:
		"""
		Chest pose from the head pose: same translation, rotation around the vertical axis only,
		identity when the head looks toward -z. Undefined when looking straight up or down.

		:param head: `{ translation, rotation }`
		:return: `{ translation, rotation }`
		"""
		x, y, z, w = head[ "rotation" ]
		### back ( 0, 0, 1 ) rotated by the head, projected on the floor: a rotation of yaw around y
		### sends ( 0, 0, 1 ) to ( sin yaw, 0, cos yaw )
		backX = 2 * ( x * z + w * y )
		backZ = 1 - 2 * ( x * x + y * y )
		yaw = math.atan2( backX, backZ )

		return {
			"translation": head[ "translation" ][ : ],
			"rotation": [ 0, math.sin( yaw / 2 ), 0, math.cos( yaw / 2 ) ]
		}

	def _updatePart ( self, role: str, pose: dict ) -> None:
		"""
		:param role: one of roles, ignored without part
		:param pose: `{ translation, rotation }`
		"""
		part = self.getPart( role )
		if part is not None:
			part.updateTransform( pose )

	def _releaseParts ( self, children: list ) -> None:
		"""
		Unassigns the roles of children that left the avatar, locally.

		:param children: module UUIDs
		"""
		released = { role: None for role, UUID in self._parts.items( ) if UUID is not None and UUID in children }
		if released:
			self.setParts( released )


ModuleTypes.register( AvatarModule )
