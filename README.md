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

## Layout

Same folders as the JS SyncModules. Import the package, not the files: importing it registers every type.

| Folder | Content |
|---|---|
| `Core/` | `ModuleCore`, `ModuleTypes`, `ModulesRegistry`, `TemplateModule`, `utils` |
| `values/` | Boolean, Color, File, Note, Ping, Scalar, Switch, TextLog, Text, Trigger, Vector3 |
| `menu/` | Menu, Button, ColorPicker, Label, Selector, Slider, TextInput, Toggle |
| `objects/` | Avatar, BezierCurve, BezierPatch, Displays, GLTF, Image360, Image, Mesh, OCamera, OPrimitive, Object, Points, Primitive, Skeleton, Transform |
| `lights/` | Light ( abstract ), AmbientLight, DirectionalLight, PointLight, SpotLight |
| `audio/` | Audio, PositionalAudio |
| `legacy/` | Camera, Line |

## Modules

| Base | Types |
|---|---|
| `ModuleCore` | `ScalarModule`, `SwitchModule`, `TextModule`, `Vector3Module`, `TriggerModule`, `LineModule`, `TextLogModule`, `PingModule`, `TransformModule`, `FileModule`, `PointsModule`, `SkeletonModule`, `BooleanModule`, `ColorModule`, `MenuModule` |
| `TransformModule` | `CameraModule`, `PrimitiveModule`, `ObjectModule` ( scene graph ) |
| `ObjectModule` | `OPrimitiveModule`, `MeshModule`, `ImageModule`, `Image360Module`, `NoteModule`, `AudioModule`, `PositionalAudioModule`, `AvatarModule`, `DisplaysModule`, `OCameraModule`, and the lights: `AmbientLightModule`, `DirectionalLightModule`, `PointLightModule`, `SpotLightModule` |
| `PointsModule` | `BezierCurveModule`, `BezierPatchModule` |
| `FileModule` | `GLTFModule` |
| `BooleanModule` | `ToggleModule` |
| `ColorModule` | `ColorPickerModule` |
| `ScalarModule` | `SliderModule` |
| `TextLogModule` | `SelectorModule` |
| `TextModule` | `TextInputModule`, `LabelModule` |
| `TriggerModule` | `ButtonModule` |

42 types, as in JS SyncModules `fb44c28`. SwitchModule is deprecated: use BooleanModule ( ToggleModule in menus ). File, GLTF, Points, BezierCurve, BezierPatch, Primitive and Skeleton are JS legacy types, ported for wire compatibility.

Every module has tags: `addTag( tag, sync )`, `removeTag( tag, sync )`, `hasTag( tag )`, `tags`. Adding a present tag or removing a missing one does nothing. A tag that is not a string is ignored with a warning. `tags` is in the state only when not empty.

`input` and `output` go through `decode( payload )` and `encode( command, data )`: placeholders as in JS, for later changes of the data format. Override them in a subclass, not in the callers.

To add a type, copy `Core/TemplateModule.py` and import it in `__init__.py`.

## Differences with JS

- Change callbacks always take `( data, change )`.
- Vectors can be lists, tuples, numpy arrays or Blender vectors. They are stored as lists.
- Conventions are those of three.js: quaternions are `[ x, y, z, w ]` ( Blender: `[ w, x, y, z ]` ), Y is up ( Blender: Z ), matrices are flat and column by column.
- An unset image, mesh or audio file is `None`.
- `ModulesRegistry.UUID` ( static ) is `ModulesRegistry.registryUUID`, `ModuleTypes.list` is a method.
- Modules are not thread safe: use a registry from one thread.
- `Date.now` is `utils.now( )`. Tests pin it with `utils.setClock( lambda: ms )` and set it back with `utils.setClock( None )`.
