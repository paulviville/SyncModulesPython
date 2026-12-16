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


_clock = None ### function( ) -> ms, replaces the real clock when set ( tests, harness )


def now ( ) -> int:
	"""
	:return: current time in ms, same as Date.now( ) in JS
	"""
	if _clock is not None:
		return _clock( )
	return int( time.time( ) * 1000 )


def setClock ( clock ) -> None:
	"""
	Replaces the clock used by now( ), as tests pin Date.now in JS.

	:param clock: function( ) -> ms, None for the real clock
	"""
	global _clock
	_clock = clock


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


def truthy ( value ) -> bool:
	"""
	JS truthiness: None, False, 0, NaN and "" are falsy, everything else ( empty lists and dicts
	included ) is truthy. Used where the JS reference tests `if ( value )` or `value || default`.

	:param value: any value
	:return: True if JS would treat the value as true
	"""
	if value is None or value is False or value == "":
		return False
	if isinstance( value, ( int, float ) ) and not isinstance( value, bool ):
		return value == value and value != 0
	return True


def orDefault ( values, i: int, default ):
	"""
	JS `values[ i ] || default`: the default for missing and falsy components.

	:param values: sequence
	:param i: index
	:param default: used when the component is missing or falsy
	:return: component or default
	"""
	value = values[ i ] if 0 <= i < len( values ) else None
	return value if truthy( value ) else default
