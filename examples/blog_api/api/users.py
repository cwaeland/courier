"""User management endpoints"""
from courier.routing.api_method import APIMethod
from courier.routing.exc import APIError
from voluptuous import Schema, Required, Email

# In-memory storage (replace with database in production)
USERS = {
    1: {"user_id": 1, "user_name": "alice", "email": "alice@example.com"},
    2: {"user_id": 2, "user_name": "bob", "email": "bob@example.com"}
}
NEXT_USER_ID = 3


class Users(APIMethod):
    """Handle user collection endpoints"""

    @staticmethod
    @APIMethod.public(http_method="get", requires_auth=False)
    def get(self, request):
        """List all users"""
        return {
            "users": list(USERS.values()),
            "total": len(USERS)
        }

    @staticmethod
    @APIMethod.public(
        http_method="post",
        api_schema=Schema({
            Required("userName"): str,
            Required("email"): Email()
        }),
        requires_auth=False
    )
    def post(self, request):
        """Create a new user"""
        global NEXT_USER_ID

        params = request["params"]

        # Check if email already exists
        for user in USERS.values():
            if user["email"] == params["email"]:
                raise APIError("DuplicateEmail", "Email already exists")

        # Create new user
        user_id = NEXT_USER_ID
        NEXT_USER_ID += 1

        user = {
            "user_id": user_id,
            "user_name": params["user_name"],
            "email": params["email"]
        }

        USERS[user_id] = user

        return {
            "user": user,
            "message": "User created successfully"
        }


class User(APIMethod):
    """Handle individual user endpoints"""

    @staticmethod
    def is_detail():
        return True

    @staticmethod
    def get_base_schema():
        return {"userId": int}

    @staticmethod
    @APIMethod.public(http_method="get", requires_auth=False)
    def get(self, request):
        """Get a specific user"""
        user_id = request["params"]["user_id"]

        if user_id not in USERS:
            raise APIError("UserNotFound", f"User {user_id} does not exist")

        return {"user": USERS[user_id]}

    @staticmethod
    @APIMethod.public(http_method="delete", requires_auth=False)
    def delete(self, request):
        """Delete a user"""
        user_id = request["params"]["user_id"]

        if user_id not in USERS:
            raise APIError("UserNotFound", f"User {user_id} does not exist")

        user = USERS.pop(user_id)

        return {
            "message": f"User {user_id} deleted successfully",
            "user": user
        }
