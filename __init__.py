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
from .lights.LightModule import LightModule

from .lights.AmbientLightModule import AmbientLightModule
from .audio.AudioModule import AudioModule
from .objects.AvatarModule import AvatarModule
from .objects.BezierCurveModule import BezierCurveModule
from .objects.BezierPatchModule import BezierPatchModule
from .values.BooleanModule import BooleanModule
from .menu.ButtonModule import ButtonModule
from .legacy.CameraModule import CameraModule
from .values.ColorModule import ColorModule
from .menu.ColorPickerModule import ColorPickerModule
from .lights.DirectionalLightModule import DirectionalLightModule
from .objects.DisplaysModule import DisplaysModule
from .values.FileModule import FileModule
from .objects.GLTFModule import GLTFModule
from .objects.Image360Module import Image360Module
from .objects.ImageModule import ImageModule
from .menu.LabelModule import LabelModule
from .legacy.LineModule import LineModule
from .menu.MenuModule import MenuModule
from .objects.MeshModule import MeshModule
from .values.NoteModule import NoteModule
from .objects.ObjectModule import ObjectModule
from .objects.OCameraModule import OCameraModule
from .objects.OPrimitiveModule import OPrimitiveModule
from .values.PingModule import PingModule
from .lights.PointLightModule import PointLightModule
from .objects.PointsModule import PointsModule
from .audio.PositionalAudioModule import PositionalAudioModule
from .objects.PrimitiveModule import PrimitiveModule
from .values.ScalarModule import ScalarModule
from .menu.SelectorModule import SelectorModule
from .objects.SkeletonModule import SkeletonModule
from .menu.SliderModule import SliderModule
from .lights.SpotLightModule import SpotLightModule
from .values.SwitchModule import SwitchModule
from .menu.TextInputModule import TextInputModule
from .values.TextLogModule import TextLogModule
from .values.TextModule import TextModule
from .menu.ToggleModule import ToggleModule
from .objects.TransformModule import TransformModule
from .values.TriggerModule import TriggerModule
from .values.Vector3Module import Vector3Module
