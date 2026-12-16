import re

from ..Core.ModuleTypes import ModuleTypes
from ..Core.utils import orDefault, toPlain, truthy
from ..values.FileModule import FileModule

ROOT_UUID = "00000000-0000-0000-0000-000000000000"


def _parseInt ( value ):
	"""
	JS parseInt: leading integer of the text.

	:param value: any value
	:return: int, None for NaN ( null in JSON, as JSON.stringify writes NaN )
	"""
	match = re.match( r"\s*([+-]?\d+)", str( value ) )
	return int( match.group( 1 ) ) if match else None


class GLTFModule ( FileModule ):
	"""
	glTF file with synchronized node transforms and a lock.

	Node: `{ UUID, parent, children, transform, locked }`. Nodes map: `[ { nodeId, nodeUUID } ]`.
	Legacy, kept for compatibility.
	"""

	rootUUID = ROOT_UUID

	type = "GLTFModule"

	class commands ( FileModule.commands ):
		setSceneGraph = "SET_SCENE_GRAPH"
		setNodes = "SET_NODES"
		updateNodes = "UPDATE_NODES"
		setNodesMap = "SET_NODES_MAP"
		clear = "CLEAR"
		lock = "LOCK"
		### TODO

	def __init__ ( self, UUID: str=None, label: str=None ):
		"""
		:param UUID: random if omitted
		:param label: type if omitted
		"""
		self._sceneGraph = SceneGraph( )
		self._nodesMap = { } ### node id -> node UUID

		super( ).__init__( UUID, label )

		self.setOnCommand( self.commands.setNodes, lambda data: self.setNodes( data[ "nodes" ] ) )
		self.setOnCommand( self.commands.updateNodes, lambda data: self.updateNodes( data[ "nodes" ] ) )
		self.setOnCommand( self.commands.setNodesMap, lambda data: self.setNodesMap( data[ "nodesMap" ] ) )
		self.setOnCommand( self.commands.lock, lambda data: self.setLock( data[ "lock" ] ) )

	@property
	def nodeUUIDs ( self ) -> list:
		return self._sceneGraph.nodeUUIDs

	@property
	def nodesMap ( self ) -> list:
		"""
		:return: `[ { nodeId, nodeUUID } ]`
		"""
		return [ { "nodeId": nodeId, "nodeUUID": nodeUUID } for nodeId, nodeUUID in self._nodesMap.items( ) ]

	@property
	def nodes ( self ) -> list:
		return self._sceneGraph.nodes

	def nodeTransform ( self, nodeUUID: str ) -> dict:
		return self._sceneGraph.nodeTransform( nodeUUID )

	def setNodesMap ( self, nodesMap: list, sync: bool=False ) -> None:
		"""
		:param nodesMap: `[ { nodeId, nodeUUID } ]`, node ids are parsed as integers
		:param sync: send the command to the other peers
		"""
		for entry in nodesMap:
			self._nodesMap[ _parseInt( entry[ "nodeId" ] ) ] = entry[ "nodeUUID" ]

		self.onChange( self.commands.setNodesMap, { "nodesMap": toPlain( nodesMap ) } )

		if sync is True:
			self.output( self.commands.setNodesMap, { "nodesMap": toPlain( nodesMap ) } )

	def setNodes ( self, nodes: list, sync: bool=False ) -> None:
		"""
		:param nodes: nodes to add or reset
		:param sync: send the command to the other peers
		"""
		nodeUUIDs = [ ]
		for node in nodes:
			self._sceneGraph.addNode( node )
			nodeUUIDs.append( node[ "UUID" ] )

		nodesData = self._sceneGraph.nodesData( nodeUUIDs )

		self.onChange( self.commands.setNodes, { "nodes": nodesData } )

		if sync is True:
			self.output( self.commands.setNodes, { "nodes": nodesData } )

	def updateNodes ( self, nodes: list, sync: bool=False ) -> None:
		"""
		:param nodes: partial nodes, unknown nodes fail ( as in JS )
		:param sync: send the command to the other peers
		"""
		nodeUUIDs = [ ]
		for node in nodes:
			self._sceneGraph.updateNode( node )
			nodeUUIDs.append( node[ "UUID" ] )

		nodesData = self._sceneGraph.nodesData( nodeUUIDs )

		self.onChange( self.commands.updateNodes, { "nodes": nodesData } )

		if sync is True:
			self.output( self.commands.updateNodes, { "nodes": nodesData } )

	def setLock ( self, lock: bool, sync: bool=False ) -> None:
		"""
		Stored by ModuleCore ( notifies commands.setLock too ), sent as LOCK: the command deployed
		peers know for GLTFModule.

		:param lock: locked or not
		:param sync: send the command to the other peers
		"""
		super( ).setLock( lock )

		self.onChange( self.commands.lock, { "lock": self.lock } )

		if sync is True:
			self.output( self.commands.lock, { "lock": self.lock } )

	def getState ( self ) -> dict:
		return {
			**super( ).getState( ),
			"nodesMap": self.nodesMap,
			"nodes": self._sceneGraph.nodes
		}

	def setState ( self, state: dict ) -> None:
		super( ).setState( state )
		if "nodesMap" in state:
			self.setNodesMap( state[ "nodesMap" ] )
		if "nodes" in state:
			self.setNodes( state[ "nodes" ] )


class SceneGraph:
	"""
	Node hierarchy, transforms and lock flags of a GLTFModule, not synchronized by itself.
	Legacy, kept for compatibility.
	"""

	def __init__ ( self ):
		self._nodes = { } ### UUID -> None, a set in order
		self._roots = { }
		self._parent = { }
		self._children = { } ### UUID -> { child UUID -> None }
		self._transform = { }
		self._locked = { }

	def addNode ( self, node: dict ) -> None:
		UUID = node[ "UUID" ]
		self._nodes[ UUID ] = None

		if self._parent.get( UUID ) is None:
			parent = node.get( "parent" )
			self._parent[ UUID ] = parent if parent is not None else ROOT_UUID
			self._roots[ UUID ] = None

		children = node.get( "children" )
		self._children[ UUID ] = dict.fromkeys( children if children is not None else [ ] )
		for childUUID in self._children[ UUID ]:
			self._parent[ childUUID ] = UUID
			self._roots.pop( childUUID, None )

		transform = node.get( "transform" ) or { }
		self._transform[ UUID ] = {
			"translation": toPlain( list( _defined( transform.get( "translation" ), [ 0, 0, 0 ] ) ) ),
			"rotation": toPlain( list( _defined( transform.get( "rotation" ), [ 0, 0, 0, 1 ] ) ) ),
			"scale": toPlain( list( _defined( transform.get( "scale" ), [ 1, 1, 1 ] ) ) )
		}

		self._locked[ UUID ] = False

	def updateNode ( self, node: dict ) -> None:
		UUID = node[ "UUID" ]
		if UUID not in self._nodes:
			return

		if truthy( node.get( "parent" ) ):
			self._parent[ UUID ] = node[ "parent" ]

		if truthy( node.get( "children" ) ):
			self._children[ UUID ] = dict.fromkeys( node[ "children" ] )

		transform = node.get( "transform" )
		if truthy( transform ):
			current = self._transform[ UUID ]
			for name, default in ( ( "translation", 0 ), ( "rotation", 0 ), ( "scale", 1 ) ):
				if truthy( transform.get( name ) ):
					values = toPlain( list( transform[ name ] ) )
					current[ name ] = [ orDefault( values, i, default ) for i in range( len( current[ name ] ) ) ]

		if truthy( node.get( "locked" ) ):
			self._locked[ UUID ] = node[ "locked" ]

	@property
	def nodeUUIDs ( self ) -> list:
		return [ *self._nodes ]

	def nodeTransform ( self, nodeUUID: str ) -> dict:
		"""
		:raises KeyError: for an unknown node ( JS throws too )
		"""
		return toPlain( self._transform[ nodeUUID ] )

	def nodeParent ( self, nodeUUID: str ):
		return self._parent.get( nodeUUID )

	def nodeChildren ( self, nodeUUID: str ) -> list:
		return [ *self._children.get( nodeUUID, { } ) ]

	def nodeLocked ( self, nodeUUID: str ):
		return self._locked.get( nodeUUID )

	def nodesData ( self, nodeUUIDs: list ) -> list:
		nodes = [ ]
		for UUID in nodeUUIDs:
			node = {
				"UUID": UUID,
				"parent": self.nodeParent( UUID ),
				"children": self.nodeChildren( UUID ),
				"transform": self.nodeTransform( UUID ),
				"locked": self.nodeLocked( UUID )
			}
			### JS undefined: no key in JSON
			nodes.append( { key: value for key, value in node.items( ) if value is not None } )
		return nodes

	def clear ( self ) -> None:
		self._nodes.clear( )
		self._roots.clear( )
		self._parent.clear( )
		self._children.clear( )
		self._locked.clear( )

	@property
	def nodes ( self ) -> list:
		return self.nodesData( [ *self._nodes ] )

	def lockNode ( self, nodeUUID: str ) -> None:
		self._locked[ nodeUUID ] = True

	def unlockNode ( self, nodeUUID: str ) -> None:
		self._locked[ nodeUUID ] = False

	def locked ( self, nodeUUID: str ) -> bool:
		"""
		True if the node, one of its parents or one of its children is locked.
		Not ported as is: the JS version reads its Maps with [ ] and fails, unused there.
		"""
		locked = bool( self._locked.get( nodeUUID ) )
		parentUUID = self._parent.get( nodeUUID )
		while parentUUID is not None and parentUUID != ROOT_UUID:
			locked |= bool( self._locked.get( parentUUID ) )
			parentUUID = self._parent.get( parentUUID )
		childrenUUIDs = self.nodeChildren( nodeUUID )
		for childUUID in childrenUUIDs:
			locked |= bool( self._locked.get( childUUID ) )
			childrenUUIDs.extend( self.nodeChildren( childUUID ) )
		return locked


def _defined ( value, default ):
	"""
	:return: JS `value ?? default`
	"""
	return value if value is not None else default


ModuleTypes.register( GLTFModule )
