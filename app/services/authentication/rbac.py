from enum import IntEnum
from functools import wraps
from flask_login import current_user
from flask_api import status

class Role(IntEnum):
    HEALTHAGENT = 1
    BRAININNOV = 2

class User:
    """
    Represents a user in the system.

    Attributes:
        name (str): The name of the user.
        access_level (Role): The role or access level of the user.
    """

    def __init__(self, name: str, role: Role):
        self.name = name
        self.access_level = role

    @staticmethod
    def is_authenticated():
        return True

    @staticmethod
    def is_active():
        return True

    @staticmethod
    def is_anonymous():
        return False

    def get_id(self):
        return self.name

    def get_role(self):
        return self.access_level

    def allowed(self, access_level):
        return self.access_level >= access_level

def check_access(access_level):
    """
    Decorator function that checks if the current user has the specified access level.

    Args:
        access_level (str): The access level required for the decorated function.

    Returns:
        function: The decorated function.

    Raises:
        None

    Examples:
        @check_access('admin')
        def admin_only_function():
            # Function code here
            pass

    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return 'Please log in.', status.HTTP_401_UNAUTHORIZED

            if not current_user.allowed(access_level):
                return 'User not authorized.', status.HTTP_401_UNAUTHORIZED
            return f(*args, **kwargs)
        return decorated_function
    return decorator
