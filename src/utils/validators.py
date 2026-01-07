"""
Validation utilities for the Travel Agent Application.
"""

from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, date
import re


def validate_airport_code(code: str) -> Tuple[bool, Optional[str]]:
    """
    Validate an airport IATA code.
    
    Args:
        code: Airport code to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not code:
        return False, "Airport code is required"
    
    code = code.strip().upper()
    
    if len(code) != 3:
        return False, "Airport code must be exactly 3 characters"
    
    if not code.isalpha():
        return False, "Airport code must contain only letters"
    
    return True, None


def validate_date_range(
    start_date: date,
    end_date: date,
    max_days: int = 365
) -> Tuple[bool, Optional[str]]:
    """
    Validate a date range for travel.
    
    Args:
        start_date: Start date of travel
        end_date: End date of travel
        max_days: Maximum allowed trip duration
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    today = date.today()
    
    if start_date < today:
        return False, "Start date cannot be in the past"
    
    if end_date < start_date:
        return False, "End date must be after start date"
    
    duration = (end_date - start_date).days
    
    if duration > max_days:
        return False, f"Trip duration cannot exceed {max_days} days"
    
    if duration == 0:
        return False, "Trip must be at least 1 day"
    
    return True, None


def validate_passenger_count(
    adults: int,
    children: int = 0,
    infants: int = 0,
    max_total: int = 9
) -> Tuple[bool, Optional[str]]:
    """
    Validate passenger count.
    
    Args:
        adults: Number of adult passengers
        children: Number of child passengers
        infants: Number of infant passengers
        max_total: Maximum total passengers allowed
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if adults < 1:
        return False, "At least 1 adult is required"
    
    if children < 0 or infants < 0:
        return False, "Passenger counts cannot be negative"
    
    total = adults + children + infants
    
    if total > max_total:
        return False, f"Maximum {max_total} passengers allowed"
    
    if infants > adults:
        return False, "Number of infants cannot exceed number of adults"
    
    return True, None


def validate_budget(
    budget: float,
    currency: str = "USD",
    min_amount: float = 0,
    max_amount: float = 1000000
) -> Tuple[bool, Optional[str]]:
    """
    Validate a travel budget.
    
    Args:
        budget: Budget amount
        currency: Currency code
        min_amount: Minimum allowed budget
        max_amount: Maximum allowed budget
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if budget < min_amount:
        return False, f"Budget must be at least {min_amount} {currency}"
    
    if budget > max_amount:
        return False, f"Budget cannot exceed {max_amount} {currency}"
    
    return True, None


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate an email address.
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email:
        return False, "Email is required"
    
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    
    if not re.match(pattern, email):
        return False, "Invalid email format"
    
    return True, None


def validate_phone(phone: str) -> Tuple[bool, Optional[str]]:
    """
    Validate a phone number.
    
    Args:
        phone: Phone number to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"
    
    # Remove common separators
    cleaned = re.sub(r"[\s\-\.\(\)\+]", "", phone)
    
    if not cleaned.isdigit():
        return False, "Phone number must contain only digits"
    
    if len(cleaned) < 10 or len(cleaned) > 15:
        return False, "Phone number must be between 10-15 digits"
    
    return True, None


def validate_search_request(request: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate a complete search request.
    
    Args:
        request: Search request dictionary
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    # Validate origin
    if "origin" in request:
        valid, error = validate_airport_code(request["origin"])
        if not valid:
            errors.append(f"Origin: {error}")
    else:
        errors.append("Origin airport is required")
    
    # Validate destination
    if "destination" in request:
        valid, error = validate_airport_code(request["destination"])
        if not valid:
            errors.append(f"Destination: {error}")
    else:
        errors.append("Destination airport is required")
    
    # Validate dates
    if "departure_date" in request and "return_date" in request:
        start = request["departure_date"]
        end = request["return_date"]
        
        if isinstance(start, str):
            start = datetime.fromisoformat(start).date()
        if isinstance(end, str):
            end = datetime.fromisoformat(end).date()
        
        valid, error = validate_date_range(start, end)
        if not valid:
            errors.append(f"Dates: {error}")
    elif "departure_date" not in request:
        errors.append("Departure date is required")
    
    # Validate passengers
    if "passengers" in request:
        passengers = request["passengers"]
        valid, error = validate_passenger_count(
            passengers.get("adults", 0),
            passengers.get("children", 0),
            passengers.get("infants", 0)
        )
        if not valid:
            errors.append(f"Passengers: {error}")
    
    return len(errors) == 0, errors


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input text.
    
    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Trim whitespace
    text = text.strip()
    
    # Remove control characters
    text = "".join(char for char in text if char.isprintable() or char == "\n")
    
    # Limit length
    if len(text) > max_length:
        text = text[:max_length]
    
    return text
