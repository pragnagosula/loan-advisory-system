# backend/test_imports.py - Run this to check if everything imports correctly

import sys
print("Python version:", sys.version)
print("\n" + "="*50)

print("\n1. Testing database connection...")
try:
    from app.database import users_collection
    print("✓ Database connection OK")
except Exception as e:
    print(f"✗ Database error: {e}")

print("\n2. Testing auth service...")
try:
    from app.services.auth_service import get_current_user
    print("✓ Auth service OK")
except Exception as e:
    print(f"✗ Auth service error: {e}")

print("\n3. Testing ML service...")
try:
    from app.services.ml_service import LoanPredictionService
    ml = LoanPredictionService()
    print("✓ ML service OK")
except Exception as e:
    print(f"✗ ML service error: {e}")

print("\n4. Testing auth router...")
try:
    from app.routers import auth
    print(f"✓ Auth router OK - Prefix: {auth.router.prefix}")
except Exception as e:
    print(f"✗ Auth router error: {e}")

print("\n5. Testing upload router...")
try:
    from app.routers import upload
    print(f"✓ Upload router OK - Prefix: {upload.router.prefix}")
except Exception as e:
    print(f"✗ Upload router error: {e}")

print("\n6. Testing predict router...")
try:
    from app.routers import predict
    print(f"✓ Predict router OK - Prefix: {predict.router.prefix}")
    print(f"  Routes in predict router:")
    for route in predict.router.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            print(f"    {list(route.methods)[0]:8s} {route.path}")
except Exception as e:
    print(f"✗ Predict router error: {e}")
    import traceback
    traceback.print_exc()

print("\n7. Testing main app...")
try:
    from app.main import app
    print("✓ Main app OK")
    print(f"\n  All routes in app:")
    for route in app.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            print(f"    {list(route.methods)[0]:8s} {route.path}")
except Exception as e:
    print(f"✗ Main app error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*50)
print("Diagnostic complete!")
print("="*50)