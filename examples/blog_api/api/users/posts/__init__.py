"""User's posts endpoint - demonstrates nested resources"""
from courier.routing.api_method import APIMethod
from courier.routing.exc import APIError
import sys
import os

# Import POSTS from the posts module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))
from api.posts import POSTS
from api.users import USERS


class Posts(APIMethod):
    """Get all posts for a specific user"""

    @staticmethod
    @APIMethod.public(http_method="get", requires_auth=False)
    def get(self, request):
        """List all posts by a specific user"""
        user_id = request["params"]["user_id"]

        # Check if user exists
        if user_id not in USERS:
            raise APIError("UserNotFound", f"User {user_id} does not exist")

        # Filter posts by user_id
        user_posts = [
            post for post in POSTS.values()
            if post["user_id"] == user_id
        ]

        return {
            "posts": user_posts,
            "total": len(user_posts),
            "user_id": user_id
        }
