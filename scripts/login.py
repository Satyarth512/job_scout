import sys
import os

# Add project root to path so we can import 'core'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.browser import BrowserManager

def login_flow():
    email = input("Enter LinkedIn Email: ")
    password = input("Enter LinkedIn Password: ")
    
    manager = BrowserManager()
    manager.start(headless=False)
    
    try:
        manager.login(email, password)
    finally:
        manager.stop()

if __name__ == "__main__":
    login_flow()
