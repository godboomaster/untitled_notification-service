import re

def validate_notification(data):
    if not data:
        return False, "Request body cannot be empty"
    
    for field in ["type", "recipient", "message"]:
        if field not in data or not data[field]:
            return False, f"Missing required field: {field}"
            
    n_type = data["type"]
    recipient = data["recipient"]
    
    if n_type == "email":
        if not re.match(r"[^@]+@[^@]+\.[^@]+", recipient):
            return False, "Invalid email format"
    elif n_type == "sms":
        if not re.match(r"^\+?[\d\s\-\(\)]+$", recipient):
            return False, "Invalid phone number format"
    elif n_type == "telegram":
        if not (recipient.startswith("@") or recipient.lstrip("-").isdigit()):
             return False, "Invalid telegram recipient format"
    else:
        return False, f"Unsupported notification type: {n_type}"
        
    return True, None