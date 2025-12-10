# test_data.py
import json

def test_data_files():
    try:
        with open('data/users.json', 'r') as f:
            users = json.load(f)
            print(f"Users in database: {len(users)}")
            for user in users:
                print(f"  - {user['username']} ({user['role']})")
    except:
        print("No users file found or error reading it")

if __name__ == "__main__":
    test_data_files()