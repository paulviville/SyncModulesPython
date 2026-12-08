"""
SyncModules, Python port: modules synchronized between peers.

Importing the package registers every module type in ModuleTypes: a type that was never imported
is unknown to ModulesRegistry.
"""

from .Core.ModuleCore import ModuleCore
from .Core.ModuleTypes import ModuleTypes
from .Core.ModulesRegistry import ModulesRegistry
from .Core.utils import newUUID, toJSON

### Abstract, not registered
from .LightModule import LightModule

from .AmbientLightModule import AmbientLightModule
from .AudioModule import AudioModule
from .AvatarModule import AvatarModule
from .CameraModule import CameraModule
from .DirectionalLightModule import DirectionalLightModule
from .DisplaysModule import DisplaysModule
from .Image360Module import Image360Module
from .ImageModule import ImageModule
from .LineModule import LineModule
from .MeshModule import MeshModule
from .NoteModule import NoteModule
from .ObjectModule import ObjectModule
from .OPrimitiveModule import OPrimitiveModule
from .PingModule import PingModule
from .PointLightModule import PointLightModule
from .PositionalAudioModule import PositionalAudioModule
from .ScalarModule import ScalarModule
from .SpotLightModule import SpotLightModule
from .SwitchModule import SwitchModule
from .TextLogModule import TextLogModule
from .TextModule import TextModule
from .TransformModule import TransformModule
from .TriggerModule import TriggerModule
from .Vector3Module import Vector3Module
