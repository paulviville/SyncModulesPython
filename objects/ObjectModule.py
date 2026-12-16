from ..Core.ModuleTypes import ModuleTypes
from .TransformModule import TransformModule


class ObjectModule ( TransformModule ):
	"""
	Node of the scene graph: a transform with a parent and children.
	Children are other ObjectModules of the same registry, by UUID. A module without parent has
	the root UUID ( the registry UUID ) as parent.
	"""

	type = "ObjectModule"
	rootUUID = "00000000-0000-0000-0000-000000000000"

	class commands ( TransformModule.commands ):
		addChildren = "ADD_CHILDREN"
		removeChildren = "REMOVE_CHILDREN"

	class changes:
		### local changes, not commands: notified with setOnChange, never sent
		setParent = "SET_PARENT" ### data { parent }, set by the parent addChildren / removeChildren

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		super( ).__init__( UUID, label )

		self._parent = self.rootUUID
		self._children = { } ### children modules UUID -> True, a set that keeps the order

		self.setOnCommand( self.commands.addChildren, lambda data: self.addChildren( data[ "children" ] ) )
		self.setOnCommand( self.commands.removeChildren, lambda data: self.removeChildren( data[ "children" ] ) )

	@property
	def children ( self ) -> list:
		"""
		:return: children UUIDs, copy
		"""
		return [ *self._children ]

	@property
	def parent ( self ) -> str:
		"""
		:return: parent UUID, root UUID if none
		"""
		return self._parent

	@property
	def isObject ( self ) -> bool:
		"""
		:return: True, duck typing for scene graph members
		"""
		return True

	def addChildren ( self, children: list, sync: bool=False ) -> None:
		"""
		Adds children. A child already under another parent is moved ( removed from the previous
		parent locally, every peer applies the same command ). Ignored: self, unknown or non
		ObjectModule UUIDs, and ancestors ( would create a cycle ).

		:param children: module UUIDs
		:param sync: send the command to the other peers
		"""
		addedChildren = [ ]

		for child in children:
			if child == self.UUID or self._isAncestor( child ):
				continue

			module = self._getObject( child )
			if module is None:
				continue

			if module.parent != self.UUID:
				previousParent = self._getObject( module.parent )
				if previousParent is not None:
					previousParent._detachChild( child )

			module._setParent( self.UUID )
			addedChildren.append( child )
			self._children[ child ] = True

		self.onChange( self.commands.addChildren, { "children": addedChildren[ : ] } )

		if sync is True:
			self.output( self.commands.addChildren, { "children": addedChildren } )

	def removeChildren ( self, children: list, sync: bool=False ) -> None:
		"""
		Removes children, they go back to the root.

		:param children: module UUIDs
		:param sync: send the command to the other peers
		"""
		removedChildren = [ ]

		for child in children:
			if child not in self._children:
				continue

			module = self._getObject( child )
			if module is not None:
				module._setParent( self.rootUUID )
			removedChildren.append( child )
			self._children.pop( child, None )

		self.onChange( self.commands.removeChildren, { "children": removedChildren[ : ] } )

		if sync is True:
			self.output( self.commands.removeChildren, { "children": removedChildren } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"children": self.children
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "children" in state:
			self.addChildren( state[ "children" ] )

	def delete ( self, sync: bool=False ) -> None:
		"""
		Detaches from the parent and releases the children.

		:param sync: True only for a local synced removal: received removals are applied locally
			by every peer and must not be sent back
		"""
		parent = self._getObject( self.parent )
		if parent is not None:
			parent.removeChildren( [ self.UUID ], sync )

		self.removeChildren( self.children, sync )

		super( ).delete( sync )

	def _setParent ( self, parentUUID: str ) -> None:
		"""
		Only called by the parent's addChildren / removeChildren. Notifies changes.setParent.

		:param parentUUID: root UUID if none
		"""
		if parentUUID == self._parent:
			return

		self._parent = parentUUID
		self.onChange( self.changes.setParent, { "parent": parentUUID } )

	def _detachChild ( self, child: str ) -> None:
		"""
		Local removal from the children, without sync ( the child is being moved ).

		:param child: module UUID
		"""
		if self._children.pop( child, None ) is not None:
			self.onChange( self.commands.removeChildren, { "children": [ child ] } )

	def _getObject ( self, UUID: str ):
		"""
		:param UUID: module UUID
		:return: ObjectModule of the registry, None if unknown, not an ObjectModule, or without registry
		"""
		module = self.registry.getModule( UUID ) if self.registry is not None else None
		return module if getattr( module, "isObject", False ) else None

	def _isAncestor ( self, UUID: str ) -> bool:
		"""
		:param UUID: module UUID
		:return: True if UUID is this module's parent, grand parent, ...
		"""
		visited = set( )
		current = self._parent
		while current != self.rootUUID and current not in visited:
			if current == UUID:
				return True
			visited.add( current )
			module = self._getObject( current )
			if module is None:
				return False
			current = module.parent
		return False


ModuleTypes.register( ObjectModule )
