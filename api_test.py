"""
Demo script for the Python + MongoDB POC.
Start the API first: uvicorn main:app --reload
Then run: python api_test.py
"""

import json
import uuid

import requests

BASE_URL = "http://localhost:8000/users"

unique_email = f"demo.{uuid.uuid4().hex[:8]}@example.com"

print("--- 1. POST: Create a user (nested skills + profile) ---")
new_user = {
    "name": "Python Tester",
    "role": "Developer",
    "age": 30,
    "email": unique_email,
    "status": "active",
    "skills": ["Python", "MongoDB"],
    "profile": {"city": "Hyderabad", "remote": True},
}
post_response = requests.post(BASE_URL, json=new_user, timeout=10)
print(f"Status Code: {post_response.status_code}")
print(json.dumps(post_response.json(), indent=2))
created = post_response.json()
user_id = created.get("_id") or created.get("id")
print()

print("--- 2. GET: List users with pagination ---")
get_response = requests.get(BASE_URL, params={"limit": 5}, timeout=10)
print(f"Status Code: {get_response.status_code}")
body = get_response.json()
print(f"Total: {body.get('total')}, returned: {len(body.get('items', []))}")
print()

print("--- 3. GET: Filter Developers with skill=Python ---")
filter_response = requests.get(
    BASE_URL,
    params={"role": "Developer", "skill": "Python", "minAge": 25},
    timeout=10,
)
print(f"Status Code: {filter_response.status_code}")
print(json.dumps(filter_response.json(), indent=2))
print()

print("--- 4. GET: Aggregation stats by role ---")
stats_response = requests.get(f"{BASE_URL}/stats", timeout=10)
print(f"Status Code: {stats_response.status_code}")
print(json.dumps(stats_response.json(), indent=2))
print()

if user_id:
    print("--- 5. PATCH: Update user city ---")
    patch_response = requests.patch(
        f"{BASE_URL}/{user_id}",
        json={"profile": {"city": "Bengaluru", "remote": True}},
        timeout=10,
    )
    print(f"Status Code: {patch_response.status_code}")
    print(json.dumps(patch_response.json(), indent=2))
    print()

    print("--- 6. GET by id ---")
    one = requests.get(f"{BASE_URL}/{user_id}", timeout=10)
    print(f"Status Code: {one.status_code}")
    print(json.dumps(one.json(), indent=2))
