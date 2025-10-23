# Blog API Example

A simple blog API built with Courier demonstrating:
- User management
- Blog posts
- Nested resources (user's posts)
- Validation
- Error handling

## Running the Example

```bash
# From the examples/blog_api directory
python app.py
```

The API will be available at `http://localhost:5000`

## Available Endpoints

### Users
- `GET /users/` - List all users
- `POST /users/` - Create a new user
- `GET /users/{userId}/` - Get a specific user
- `DELETE /users/{userId}/` - Delete a user

### Posts
- `GET /posts/` - List all posts
- `POST /posts/` - Create a new post
- `GET /posts/{postId}/` - Get a specific post
- `PUT /posts/{postId}/` - Update a post
- `DELETE /posts/{postId}/` - Delete a post

### User's Posts
- `GET /users/{userId}/posts/` - List a user's posts

### Utility
- `GET /routes` - List all available routes

## Example Requests

```bash
# List all users
curl http://localhost:5000/users/

# Create a user
curl -X POST http://localhost:5000/users/ \
  -H "Content-Type: application/json" \
  -d '{"userName": "alice", "email": "alice@example.com"}'

# Get a specific user
curl http://localhost:5000/users/1/

# Create a post
curl -X POST http://localhost:5000/posts/ \
  -H "Content-Type: application/json" \
  -d '{"userId": 1, "title": "Hello World", "body": "This is my first post!"}'

# List a user's posts
curl http://localhost:5000/users/1/posts/

# Update a post
curl -X PUT http://localhost:5000/posts/1/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "body": "Updated content"}'

# Delete a post
curl -X DELETE http://localhost:5000/posts/1/
```
