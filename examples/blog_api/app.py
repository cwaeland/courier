"""
Blog API Example

A simple blog API demonstrating Courier's features.
"""
import os
import sys

# Add parent directory to path to import courier
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from courier import Courier

# Create Courier application
app = Courier(
    web_root_path=os.path.join(os.path.dirname(__file__), "api"),
    web_root_name="api"
)

if __name__ == "__main__":
    from werkzeug.serving import run_simple

    print("=" * 60)
    print("Blog API Example - Powered by Courier")
    print("=" * 60)
    print("")
    print("Server running at: http://localhost:5000")
    print("")
    print("Try these endpoints:")
    print("  GET  /users/              - List all users")
    print("  POST /users/              - Create a user")
    print("  GET  /users/{userId}/     - Get a specific user")
    print("  GET  /posts/              - List all posts")
    print("  POST /posts/              - Create a post")
    print("  GET  /users/{userId}/posts/ - Get user's posts")
    print("  GET  /routes              - View all routes")
    print("")
    print("Example:")
    print('  curl http://localhost:5000/users/')
    print("")
    print("=" * 60)
    print("")

    run_simple('localhost', 5000, app, use_debugger=True, use_reloader=True)
