class InvalidRuleException(Exception):
    """
    Exception raised when an invalid rule string is provided to the Game of Life model.

    Attributes:
        msg (str): Description of the error.
    """
    def __init__(self, msg: str) -> None:
        """
        Initialize the InvalidRuleException.

        Args:
            msg (str): Description of the error.
        """
        self.msg = msg
        super().__init__(msg)

class GameLogicException(Exception):
    """
    Exception raised for general errors in Game of Life logic,
    such as invalid grid size or illegal state transitions.

    Attributes:
        msg (str): Description of the error.
    """
    def __init__(self, msg: str) -> None:
        """
        Initialize the GameLogicException.

        Args:
            msg (str): Description of the error.
        """
        self.msg = msg
        super().__init__(msg)