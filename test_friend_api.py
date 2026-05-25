import requests
import json

BASE_URL = "http://localhost:8889/api"

def register(phone, password, nickname):
    url = f"{BASE_URL}/user/register"
    data = {"phone": phone, "password": password, "nickname": nickname}
    response = requests.post(url, json=data)
    result = response.json()
    print(f"Register {phone}: {result}")
    return result.get("code") == 0

def login(phone, password):
    url = f"{BASE_URL}/user/login"
    data = {"phone": phone, "password": password}
    response = requests.post(url, json=data)
    result = response.json()
    print(f"Login {phone}: {result}")
    token = response.headers.get('token')
    user_info = result.get("data", {}).get("user") if result.get("code") == 0 else None
    return token, user_info

def test_friend_api(token_a, token_b, user_a, user_b):
    headers_a = {"token": token_a}
    headers_b = {"token": token_b}
    
    print("\n=== Test: Add Friend (A adds B) ===")
    url = f"{BASE_URL}/chat/add_friend"
    data = {"friend_phone": "13800138002"}
    response = requests.post(url, json=data, headers=headers_a)
    print(f"A adds B: {response.json()}")
    
    print("\n=== Test: Get Friends (A) ===")
    url = f"{BASE_URL}/chat/get_friends"
    response = requests.post(url, headers=headers_a)
    print(f"A's friends: {response.json()}")
    
    print("\n=== Test: Get Friends (B) ===")
    url = f"{BASE_URL}/chat/get_friends"
    response = requests.post(url, headers=headers_b)
    print(f"B's friends: {response.json()}")
    
    print("\n=== Test: Get or Create Single Session ===")
    url = f"{BASE_URL}/chat/get_or_create_single_session"
    data = {"target_user_id": user_b['uid']}
    response = requests.post(url, json=data, headers=headers_a)
    print(f"Create session: {response.json()}")
    
    if response.json().get("code") == 0:
        session_id = response.json()["data"]["session_id"]
        
        print("\n=== Test: Send Message (A to B) ===")
        url = f"{BASE_URL}/chat/send_message"
        data = {"session_id": session_id, "content": "Hello from A!"}
        response = requests.post(url, json=data, headers=headers_a)
        print(f"Send message: {response.json()}")
        
        print("\n=== Test: Get Messages ===")
        url = f"{BASE_URL}/chat/get_messages"
        params = {"session_id": session_id}
        response = requests.post(url, headers=headers_a, params=params)
        print(f"Messages: {response.json()}")
        
        print("\n=== Test: Update Message (Edit) ===")
        url = f"{BASE_URL}/chat/update_message"
        data = {"msg_id": 1, "content": "Hello from A! (Edited)"}
        response = requests.post(url, json=data, headers=headers_a)
        print(f"Edit message: {response.json()}")
        
        print("\n=== Test: Delete Message (Recall) ===")
        url = f"{BASE_URL}/chat/delete_message"
        params = {"id": 1}
        response = requests.post(url, headers=headers_a, params=params)
        print(f"Delete message: {response.json()}")

if __name__ == "__main__":
    # Try to register user B if not exists
    register("13800138002", "123456", "测试用户2")
    
    token_a, user_a = login("13800138001", "123456")
    token_b, user_b = login("13800138002", "123456")
    
    print(f"User A: {user_a}")
    print(f"User B: {user_b}")
    
    if token_a and token_b and user_a and user_b:
        test_friend_api(token_a, token_b, user_a, user_b)
    else:
        print("Login failed, cannot test friend API")