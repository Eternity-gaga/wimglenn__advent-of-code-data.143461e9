class AocdError(Exception):
    """base exception for this package"""


class PuzzleLockedError(AocdError):
    """trying to access input before the unlock"""


class PuzzleUnsolvedError(AocdError):
    """answer is unknown"""


class DeadTokenError(AocdError):
    """the auth is expired/incorrect"""


class UnknownUserError(AocdError):
    """the token for this userid was not found in the cache"""


class ExampleParserError(AocdError):
    """for problems specific to the example extraction code"""
