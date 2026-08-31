"""
AEGIS Backend - Auth Constants
"""
class Roles:
    SUPER_ADMIN = "Super Admin"
    NATIONAL_COORDINATOR = "National Coordinator"
    STATE_COORDINATOR = "State Coordinator"
    DISTRICT_COORDINATOR = "District Coordinator"
    DISASTER_RESPONSE_OFFICER = "Disaster Response Officer"
    READ_ONLY = "Read Only User"

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
