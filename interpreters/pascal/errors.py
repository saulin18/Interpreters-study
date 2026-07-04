from enum import Enum

from lexer_constants import Token


class ErrorCode(Enum):
    UNEXPECTED_TOKEN = "Unexpected token"
    ID_NOT_FOUND = "Identifier not found"
    DUPLICATE_ID = "Duplicate id found"
    INVALID_TYPE = "Invalid type"
    INVALID_OPERATION = "Invalid operation"
    INVALID_ARGUMENT = "Invalid argument"
    INVALID_STATEMENT = "Invalid statement"
    INVALID_EXPRESSION = "Invalid expression"
    INVALID_PROGRAM = "Invalid program"
    INVALID_BLOCK = "Invalid block"
    INVALID_PARAMETER = "Invalid parameter"
    INVALID_RETURN = "Invalid return"
    INVALID_PARAMETERS = "Invalid parameters"
    UNEXPECTED_ERROR = "Unexpected error"


class Error(Exception):
    def __init__(
        self,
        error_code: ErrorCode | None = None,
        token: Token | None = None,
        message: str | None = None,
    ) -> None:
        self.error_code = error_code
        self.token = token
        self.message = f"{self.__class__.__name__}: {message}"
        super().__init__(self.message)


class LexerError(Error):
    pass


class ParserError(Error):
    pass


class SemanticError(Error):
    pass
