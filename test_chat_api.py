import requests
import json

BASE_URL = "http://localhost:8889/api"

def login(phone, password):
    url = f"{BASE_URL}/user/login"
    data = {"phone": phone, "password": password}
    response = requests.post(url, json=data)
    result = response.json()
    print(f"Login {phone}: {result}")
    print(f"Response headers: {dict(response.headers)}")
    # Token is in response headers
    token = response.headers.get('token')
    print(f"Token: {token}")
    return token

def test_chat_api(token, user_id):
    headers = {"token": token}
    
    print("\n=== Test: Get Friends ===")
    url = f"{BASE_URL}/chat/get_friends"
    response = requests.post(url, headers=headers)
    print(f"Get friends: {response.json()}")
    
    print("\n=== Test: Create Session ===")
    url = f"{BASE_URL}/chat/create_session"
    data = {"type": "single_de", "de_id": 1}
    response = requests.post(url, json=data, headers=headers)
    print(f"Create session: {response.json()}")
    
    if response.json().get("code") == 0:
        session_id = response.json()["data"]["session_id"]
        
        print("\n=== Test: Send Message ===")
        url = f"{BASE_URL}/chat/send_message"
        data = {"session_id": session_id, "content": "Hello!"}
        response = requests.post(url, json=data, headers=headers)
        print(f"Send message: {response.json()}")
        
        print("\n=== Test: Get Messages ===")
        url = f"{BASE_URL}/chat/get_messages"
        params = {"session_id": session_id}
        response = requests.post(url, headers=headers, params=params)
        print(f"Get messages: {response.json()}")
        
        print("\n=== Test: List Sessions ===")
        url = f"{BASE_URL}/chat/list_sessions"
        response = requests.post(url, headers=headers)
        print(f"List sessions: {response.json()}")

if __name__ == "__main__":
    token = login("13800138001", "123456")
    if token:
        test_chat_api(token, 2)
    else:
        print("Login failed, cannot test chat API")