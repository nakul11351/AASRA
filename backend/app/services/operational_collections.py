from app.database import emergencies_collection


# Use the same MongoDB database as the existing AASRA backend.

db = emergencies_collection.database


medical_suppliers_collection = db["medical_suppliers"]

medical_inventory_collection = db["medical_inventory"]

medical_requests_collection = db["medical_requests"]

delivery_agents_collection = db["delivery_agents"]

delivery_orders_collection = db["delivery_orders"]

notifications_collection = db["notifications"]

location_history_collection = db["location_history"]

audit_logs_collection = db["audit_logs"]

users_collection = db["users"]

ambulances_collection = db["ambulances"]
