from app import create_app
from core.extensions import db
from datetime import datetime

app = create_app()

with app.test_request_context('/auth/login', method='POST', data={
    "username": "admin",
    "password": "admin123"
}):
    try:
        from auth.routes import login
        res = login()
        print("Success!", res.status_code if hasattr(res, 'status_code') else res)
    except Exception as e:
        import traceback
        traceback.print_exc()
