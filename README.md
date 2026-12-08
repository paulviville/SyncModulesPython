# SyncModules - Python

Python port of [SyncModules](https://github.com/paulviville/SyncModules): modules holding a piece of state, synchronized between peers. Same API, same messages, so Python and JS clients can share an instance of SyncModules_Server.

Python 3.10 or later, no dependency. Meant to be used as a git submodule.

```python
from SyncModulesPython import ModulesRegistry

registry = ModulesRegistry( lambda payload: send( payload ) ) ### payloads to send to the other peers

scalar = registry.addModule( "ScalarModule", sync=True )
unsubscribe = scalar.setOnChange( scalar.commands.updateValue, lambda data, change: print( data[ "value" ] ) )
scalar.updateValue( 3.5, True ) ### True: also sent to the other peers

### received payloads
module = registry.getModule( payload[ "moduleUUID" ] )
if module is not None:
	module.input( payload )
```

The library does no networking. SyncModulesPython_Client has a `ClientNetwork` and a `ClientManager` to connect to the server. Use `toJSON` to write the messages: `json.dumps` writes NaN as is, and the server drops those messages.

## Modules

| Base | Types |
|---|---|
| `ModuleCore` | `ScalarModule`, `SwitchModule`, `TextModule`, `Vector3Module`, `TriggerModule`, `LineModule`, `TextLogModule`, `PingModule`, `TransformModule` |
| `TransformModule` | `CameraModule`, `DisplaysModule`, `ObjectModule` ( scene graph ) |
| `ObjectModule` | `OPrimitiveModule`, `MeshModule`, `ImageModule`, `Image360Module`, `NoteModule`, `AudioModule`, `PositionalAudioModule`, `AvatarModule`, and the lights: `AmbientLightModule`, `DirectionalLightModule`, `PointLightModule`, `SpotLightModule` |

The legacy JS types ( File, GLTF, Points, BezierCurve, BezierPatch, Primitive, Skeleton ) are not ported: the registry ignores them with a warning.

To add a type, copy `Core/TemplateModule.py` and import it in `__init__.py`.

## Differences with JS

- Change callbacks always take `( data, change )`.
- Vectors can be lists, tuples, numpy arrays or Blender vectors. They are stored as lists.
- Conventions are those of three.js: quaternions are `[ x, y, z, w ]` ( Blender: `[ w, x, y, z ]` ), Y is up ( Blender: Z ), matrices are flat and column by column.
- An unset image, mesh or audio file is `None`.
- `ModulesRegistry.UUID` ( static ) is `ModulesRegistry.registryUUID`, `ModuleTypes.list` is a method.
- Modules are not thread safe: use a registry from one thread.
