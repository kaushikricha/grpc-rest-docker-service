import grpc
import sys
import os
from concurrent import futures
from datetime import datetime

# Add the generated directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'generated'))

import user_service_pb2
import user_service_pb2_grpc

# Mock user data
mock_users = {
    1: {
        'id': 1,
        'name': 'John Doe',
        'email': 'john@example.com',
        'age': 30,
        'created_at': datetime.now().isoformat()
    },
    2: {
        'id': 2,
        'name': 'Jane Smith',
        'email': 'jane@example.com',
        'age': 25,
        'created_at': datetime.now().isoformat()
    }
}

class UserServiceServicer(user_service_pb2_grpc.UserServiceServicer):
    """Provides methods that implement functionality of the UserService server."""
    
    def GetUser(self, request, context):
        """Get user by ID."""
        user_id = request.user_id
        print(f"Python Server: GetUser called with user_id: {user_id}")
        
        if user_id in mock_users:
            user = mock_users[user_id]
            return user_service_pb2.GetUserResponse(
                user = user_service_pb2.User(
                    id=user["id"],
                    name=user["name"],
                    email=user["email"],                
                    age=user["age"],
                    created_at=user["created_at"]
                ),
                success = True,
                message = "User found"
            )
        else:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found!")
            return user_service_pb2.GetUserResponse(    
                user=user_service_pb2.User(),
                success=False,
                message="User not Found!"
            )
        
    def ListUsers(self, request, context):
        """List all users with pagination."""
        page = request.page if request.page > 0 else 1
        page_size = request.page_size if request.page_size > 0 else 10
        print(f"Python Server: ListUsers called with page: {page}, page_size: {page_size}")

        all_users = [
            user_service_pb2.User(
                id=user["id"],
                name=user["name"],
                email=user["email"],
                age=user["age"],
                created_at=user["created_at"]
            )
            for user in mock_users.values()
        ]

        total_count = len(all_users)
        
        start_index = (page-1)*page_size
        end_index = start_index + page_size
        paged_users = all_users[start_index:end_index]
       
        response = user_service_pb2.ListUsersResponse(
            users = paged_users,
            total_count=total_count,
            success=True,
            message=f"Returning {len(paged_users)} user(s) of {total_count} total."   
        )
        return response
    
    def CreateUser(self, request, context):
        """Create a new user."""
        name = request.name
        email = request.email
        age = request.age
        print(f"Python Server: CreateUser called with name: {name}, email: {email}, age: {age}")
        
        # TODO: Student Task - Implement this method
        # Hint: Create a new user with the next available ID
        # Add to mock_users dictionary and return the created user
        
        # Placeholder implementation - Students should replace this
        response = user_service_pb2.CreateUserResponse()
        response.user.CopyFrom(user_service_pb2.User())  # Empty user
        response.success = False
        response.message = "Method not implemented yet."
        
        return response

def serve():
    """Start the gRPC server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_service_pb2_grpc.add_UserServiceServicer_to_server(UserServiceServicer(), server)
    
    # Listen on port 50053
    listen_addr = '[::]:50053'
    server.add_insecure_port(listen_addr)
    server.start()
    
    print(f"Python gRPC Server starting on port 50053...")
    print(f"Server will serve UserService with {len(mock_users)} mock users")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Server stopped.")

if __name__ == '__main__':
    serve()