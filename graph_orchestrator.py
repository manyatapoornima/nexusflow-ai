import json
import os
from datetime import datetime, timedelta

def load_data():
    dir_path = os.path.join(os.path.dirname(__file__), 'data', 'authority_data.json')
    try:
        if os.path.exists(dir_path):
            with open(dir_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        return {}
    except Exception as e:
        print(f"Error loading directory: {e}")
        return {}

def route_incident_to_authority(extracted_incident_data):
    directory = load_data()

    sector = extracted_incident_data.get("sector", "UNKNOWN")
    category = extracted_incident_data.get("category", "UNKNOWN")
    location = extracted_incident_data.get("location_details", "")

    # Default dispatch response dictionary structure
    dispatch_result = {
        'status': 'Routed',
        'sector': sector,
        'category': category,
        'officer': "Unassigned",
        'contact': 'N/A',
        'urgency_score': extracted_incident_data.get("urgency_score", 5),
        'action_trigger': "In Progress",
        # Pass user information smoothly through the routing stream matrix
        'citizen_name': extracted_incident_data.get("citizen_name", "Anonymous"),
        'citizen_phone': extracted_incident_data.get("citizen_phone", "N/A"),
        'citizen_email': extracted_incident_data.get("citizen_email", "N/A")
    }    

    if sector == "Municipal":
        # Dynamic location-based keyword mapping control matrix
        if "malviya nagar" in location.lower() or "malviya" in location.lower():
            official_data = directory.get("Municipal", {}).get("Malviya Nagar", {})
        elif "vaishali nagar" in location.lower() or "vaishali" in location.lower():
            official_data = directory.get("Municipal", {}).get("Vaishali Nagar", {})
        else:
            official_data = directory.get("Municipal", {}).get("Default", {})

        # Safety fallback checks in case json object parameters are empty strings
        dispatch_result["officer"] = official_data.get("engineer_name", "Mishra Ji (HQ General Head)")
        dispatch_result["contact"] = official_data.get("contact_number", "+91-9001998877")
        dispatch_result["action_trigger"] = f"Alert: Authority notified. Ward Id: {official_data.get('ward_id', 'HQ-01')} dispatched for on-ground resolution."
        
        return dispatch_result

    elif sector == "Railways":
        if category in ["Unauthorized Passenger", "Crew Inaction", "Safety Emergency"]:
            official_data = directory.get("Railways", {}).get("RPF_Control", {})
        else:
            official_data = directory.get("Railways", {}).get("Default", {})
        
        # ✨ FIXED: Dynamically fetching from JSON, fallback to generic helpline names instead of hardcoded strings
        dispatch_result["officer"] = official_data.get("officer_name", "Railway Security Desk")
        dispatch_result["contact"] = official_data.get("contact_number", "139")
        dispatch_result["action_trigger"] = f"Alert: Railways Authority notified. Action triggered for location: '{location}'."
        
        return dispatch_result

    # Absolute ultimate fallback guard if sector doesn't match string conditions
    # Absolute ultimate fallback guard if sector doesn't match string conditions
    else:
        # Sector unknown hone par bhi hum directory se Municipal data se map kar rahe hain dynamically
        municipal_dir = directory.get("Municipal", {})
        
        if "vaishali" in location.lower():
            official_data = municipal_dir.get("Vaishali Nagar", {})
        elif "malviya" in location.lower():
            official_data = municipal_dir.get("Malviya Nagar", {})
        else:
            official_data = municipal_dir.get("Default", {})
            
        # Extracting variables directly from authority_data.json instead of hardcoding strings
        dispatch_result["officer"] = official_data.get("engineer_name", "Civic Control Room")
        dispatch_result["contact"] = official_data.get("contact_number", "N/A")
        dispatch_result["action_trigger"] = f"Alert: Fallback routing triggered. Location '{location}' assigned dynamically to nearest Municipal Zone Desk."
            
        return dispatch_result

def log_incident_to_sheet(dispatch_data):
    if not dispatch_data:
        return False
    
    now = datetime.now()
    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # 24 hour extension for officer deadline
    deadline_str = (now + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")

    ticket_id = f"NF-{now.strftime('%d%H%M%S')}"

    # Master structure mapping for data/complaints_log.json database entries
    log_entry = {
        "ticket_id": ticket_id,
        "timestamp": timestamp_str,   
        "sector": dispatch_data.get("sector"),
        "category": dispatch_data.get("category"),
        "location_details": dispatch_data.get("location_details", ""),
        "officer": dispatch_data.get("officer"),
        "contact": dispatch_data.get("contact"),
        "urgency_score": dispatch_data.get("urgency_score"),
        "status": "Routed",
        "officer_deadline": deadline_str,
        "reminders_sent": 0,
        "officer_timeline_days": 'N/A',
        "user_verification": "Pending",
        "system_feedback_rating": 0,
        "ground_work_rating": 0,
        "system_review_comment": "",
        "officer_review_comment": "",
        # Dynamic tracking fields logged cleanly for the admin table row parameters
        "citizen_name": dispatch_data.get("citizen_name", "Anonymous"),
        "citizen_phone": dispatch_data.get("citizen_phone", "N/A"),
        "citizen_email": dispatch_data.get("citizen_email", "N/A")
    }

    base_dir = os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base_dir, 'data')

    # Automatic folder initialization handler
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    log_path = os.path.join(log_dir, 'complaints_log.json')

    try:
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as file:
                try:
                    logs = json.load(file)
                except json.JSONDecodeError:
                    logs = []
        else:
            logs = []

        logs.append(log_entry)

        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(logs, f, indent=4)

        print(f"[{timestamp_str}] Ticket successfully logged to storage.")
        return True
    
    except Exception as e:
        print(f"Logging error: {e}")
        return False