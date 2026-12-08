"""
Helpers shared by the modules.
"""

import json
import math
import time
import uuid


def newUUID ( ) -> str:
	"""
	:return: random UUID ( version 4 ), as a string
	"""
	return str( uuid.uuid4( ) )


def now ( ) -> int:
	"""
	:return: current time in ms, same as Date.now( ) in JS
	"""
	return int( time.time( ) * 1000 )


def toPlain ( value ):
	"""
	Copy made of plain Python values, which can be sent as JSON.

	:param value: dict, list, tuple, numpy array or scalar ( anything with tolist ), or plain value
	:return: dict, list or plain value
	"""
	if hasattr( value, "tolist" ):
		return value.tolist( )
	if isinstance( value, dict ):
		return { key: toPlain( item ) for key, item in value.items( ) }
	if isinstance( value, ( list, tuple ) ):
		return [ toPlain( item ) for item in value ]
	return value


def components ( values, size: int, default: float=0 ) -> list:
	"""
	Fixed size list from any sequence ( list, tuple, numpy array, Blender Vector ... ).

	:param values: sequence of numbers, extra ones are ignored
	:param size: length of the result
	:param default: used for missing, None, NaN and infinite components ( the last two do not exist in JSON )
	:return: new list
	"""
	result = [ default ] * size
	for i, value in enumerate( toPlain( list( values )[ :size ] ) ):
		if value is not None and math.isfinite( value ):
			result[ i ] = value
	return result


def constantsValues ( constants: type ) -> list:
	"""
	:param constants: class holding constants, ex: OPrimitiveModule.primitiveTypes
	:return: values declared by the class itself, in order
	"""
	return [ value for name, value in vars( constants ).items( ) if not name.startswith( "_" ) ]


def toJSON ( message ) -> str:
	"""
	JSON text of a message. NaN and Infinity are written as null, like JSON.stringify does:
	json.dumps writes them as is, which is not JSON, and the server drops the whole message.

	:param message: dict made of plain values
	:return: JSON text
	"""
	try:
		return json.dumps( message, allow_nan=False, separators=( ",", ":" ) )
	except ValueError:
		return json.dumps( _finite( message ), allow_nan=False, separators=( ",", ":" ) )


def _finite ( value ):
	"""
	:param value: plain value
	:return: copy with None in place of NaN and Infinity
	"""
	if isinstance( value, float ) and not math.isfinite( value ):
		return None
	if isinstance( value, dict ):
		return { key: _finite( item ) for key, item in value.items( ) }
	if isinstance( value, ( list, tuple ) ):
		return [ _finite( item ) for item in value ]
	return value
