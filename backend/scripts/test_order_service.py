from uuid import UUID

from app.database.session import SessionLocal
from app.services.order_service import get_order_status


ALICE_ID = UUID("43ca4610-1bf4-4f6a-afe0-104d2981e30f")
BOB_ID = UUID("74773efe-8b93-4fcf-8fca-69d7656a6fed")


db = SessionLocal()

try:
    # Test 1: Alice accesses her own order
    alice_order = get_order_status(db, ALICE_ID, "ORD-1001")
    assert alice_order is not None
    print("TEST 1 PASSED: Alice can access her own order")

    # Test 2: Bob accesses his own order
    bob_order = get_order_status(db, BOB_ID, "ORD-1002")
    assert bob_order is not None
    print("TEST 2 PASSED: Bob can access his own order")

    # Test 3: Alice tries to access Bob's order
    unauthorized_alice = get_order_status(db, ALICE_ID, "ORD-1002")
    assert unauthorized_alice is None
    print("TEST 3 PASSED: Alice cannot access Bob's order")

    # Test 4: Bob tries to access Alice's order
    unauthorized_bob = get_order_status(db, BOB_ID, "ORD-1001")
    assert unauthorized_bob is None
    print("TEST 4 PASSED: Bob cannot access Alice's order")

    print("\nALL 4 SECURITY TESTS PASSED!")

finally:
    db.close()
