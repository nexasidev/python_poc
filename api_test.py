import requests
import json

# The base URL for your NestJS local server
BASE_URL = "http://localhost:3000/users"

print("--- 1. Testing POST: Creating a new user ---")
new_user = {
    "name": "Python Tester",
    "role": "Developer",
    "age": 30,
    "email": "python@example.com",
    "status": "active"
}

# The 'json' parameter automatically sets the Content-Type header to application/json
post_response = requests.post(BASE_URL, json=new_user)
print(f"Status Code: {post_response.status_code}")
print("Response Body:")
print(json.dumps(post_response.json(), indent=2))
print("\n")


print("--- 2. Testing GET: Retrieving all users ---")
get_response = requests.get(BASE_URL)
print(f"Status Code: {get_response.status_code}")
print(f"Total Users Found: {len(get_response.json())}")
print("\n")


print("--- 3. Testing GET with Query Params: Finding Developers ---")
# The 'params' dictionary automatically builds the query string (?role=Developer)
query_params = {"role": "Developer"}
filter_response = requests.get(BASE_URL, params=query_params)

print(f"Status Code: {filter_response.status_code}")
print("Filtered Users:")
print(json.dumps(filter_response.json(), indent=2))