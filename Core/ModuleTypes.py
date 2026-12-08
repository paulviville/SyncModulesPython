from .ModuleCore import ModuleCore


class ModuleTypes:
	"""
	Module classes by type name, used by ModulesRegistry to create modules.
	Each module file registers its class when imported. Not instantiated.
	"""

	_types = { } ### type -> module class

	@classmethod
	def register ( cls, Module: type ) -> type:
		"""
		Registers a module class under its type. Registering the same class again is a no-op.
		A reloaded class ( same file and name, ex: Blender reloading scripts ) replaces the previous one.

		:param Module: ModuleCore subclass
		:return: Module
		:raises ValueError: if another class already uses the type
		"""
		registered = cls._types.get( Module.type )

		if registered is not None and ( registered.__module__, registered.__qualname__ ) != ( Module.__module__, Module.__qualname__ ):
			raise ValueError( f"ModuleTypes.register: { Module.type } is already registered by another class" )

		cls._types[ Module.type ] = Module
		return Module

	@classmethod
	def get ( cls, type: str ):
		"""
		:param type: type name
		:return: module class, None if unknown
		"""
		return cls._types.get( type )

	@classmethod
	def has ( cls, type: str ) -> bool:
		"""
		:param type: type name
		:return: True if registered
		"""
		return type in cls._types

	@classmethod
	def list ( cls ) -> list:
		"""
		:return: registered type names
		"""
		return [ *cls._types ]


ModuleTypes.register( ModuleCore )
