"""Blog post management endpoints"""
from courier.routing.api_method import APIMethod
from courier.routing.exc import APIError
from voluptuous import Schema, Required
from datetime import datetime

# In-memory storage
POSTS = {
    1: {
        "post_id": 1,
        "user_id": 1,
        "title": "Welcome to My Blog",
        "body": "This is my first blog post!",
        "created_at": "2025-01-15T10:00:00"
    },
    2: {
        "post_id": 2,
        "user_id": 1,
        "title": "Learning Python",
        "body": "Python is an amazing language for web development.",
        "created_at": "2025-01-16T14:30:00"
    }
}
NEXT_POST_ID = 3


class Posts(APIMethod):
    """Handle post collection endpoints"""

    @staticmethod
    @APIMethod.public(http_method="get", requires_auth=False)
    def get(self, request):
        """List all posts"""
        return {
            "posts": list(POSTS.values()),
            "total": len(POSTS)
        }

    @staticmethod
    @APIMethod.public(
        http_method="post",
        api_schema=Schema({
            Required("userId"): int,
            Required("title"): str,
            Required("body"): str
        }),
        requires_auth=False
    )
    def post(self, request):
        """Create a new post"""
        global NEXT_POST_ID

        params = request["params"]

        # Create new post
        post_id = NEXT_POST_ID
        NEXT_POST_ID += 1

        post = {
            "post_id": post_id,
            "user_id": params["user_id"],
            "title": params["title"],
            "body": params["body"],
            "created_at": datetime.now().isoformat()
        }

        POSTS[post_id] = post

        return {
            "post": post,
            "message": "Post created successfully"
        }


class Post(APIMethod):
    """Handle individual post endpoints"""

    @staticmethod
    def is_detail():
        return True

    @staticmethod
    def get_base_schema():
        return {"postId": int}

    @staticmethod
    @APIMethod.public(http_method="get", requires_auth=False)
    def get(self, request):
        """Get a specific post"""
        post_id = request["params"]["post_id"]

        if post_id not in POSTS:
            raise APIError("PostNotFound", f"Post {post_id} does not exist")

        return {"post": POSTS[post_id]}

    @staticmethod
    @APIMethod.public(
        http_method="put",
        api_schema=Schema({
            "title": str,
            "body": str
        }),
        requires_auth=False
    )
    def put(self, request):
        """Update a post"""
        post_id = request["params"]["post_id"]
        params = request["params"]

        if post_id not in POSTS:
            raise APIError("PostNotFound", f"Post {post_id} does not exist")

        post = POSTS[post_id]

        # Update only provided fields
        if "title" in params:
            post["title"] = params["title"]
        if "body" in params:
            post["body"] = params["body"]

        return {
            "post": post,
            "message": "Post updated successfully"
        }

    @staticmethod
    @APIMethod.public(http_method="delete", requires_auth=False)
    def delete(self, request):
        """Delete a post"""
        post_id = request["params"]["post_id"]

        if post_id not in POSTS:
            raise APIError("PostNotFound", f"Post {post_id} does not exist")

        post = POSTS.pop(post_id)

        return {
            "message": f"Post {post_id} deleted successfully",
            "post": post
        }
