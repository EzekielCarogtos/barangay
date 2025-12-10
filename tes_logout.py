import requests
from flask import Flask
import webbrowser

# Test the logout functionality
print("Testing logout functionality...")
print("1. Open http://127.0.0.1:5000/clear-cache")
print("2. Login with /123")
print("3. Click logout button")
print("4. You should be redirected to login page")
print("5. Try to go back - it should redirect to login")

# Or use these direct URLs:
print("\nDirect URLs to test:")
print("- Clear cache: http://127.0.0.1:5000/clear-cache")
print("- Force logout: http://127.0.0.1:5000/force-logout")
print("- Auth status: http://127.0.0.1:5000/auth-status")