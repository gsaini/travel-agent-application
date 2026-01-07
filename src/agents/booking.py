"""
Booking Agent for the Travel Agent Application.

This agent is responsible for handling reservations and booking confirmations.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.utils.logger import get_logger
from src.utils.formatters import format_price

logger = get_logger(__name__)


class BookingInput(BaseModel):
    """Input model for booking requests."""
    booking_type: str = Field(description="Type of booking (flight, hotel, activity)")
    item_id: str = Field(description="Item identifier to book")
    traveler_info: Dict[str, Any] = Field(description="Traveler information")


class BookingAgent(BaseAgent):
    """
    Agent specialized in handling travel reservations and booking management.
    
    Capabilities:
    - Process booking requests
    - Handle reservations across providers
    - Manage booking modifications
    - Provide booking confirmations
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="BookingAgent",
            description="Handles travel reservations, confirmations, and booking management",
            **kwargs
        )
        
        # Track bookings in session (in production, this would be a database)
        self.bookings: Dict[str, Dict[str, Any]] = {}
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get booking tools."""
        
        @tool("check_availability")
        def check_availability_tool(
            booking_type: str,
            item_id: str,
            date: str = ""
        ) -> Dict[str, Any]:
            """
            Check availability for a booking.
            
            Args:
                booking_type: Type (flight, hotel, activity)
                item_id: Item identifier
                date: Date to check (YYYY-MM-DD)
                
            Returns:
                Availability status
            """
            # Mock availability check
            return {
                "booking_type": booking_type,
                "item_id": item_id,
                "date": date,
                "available": True,
                "remaining_spots": 10,
                "price_confirmed": True,
                "checked_at": datetime.utcnow().isoformat()
            }
        
        @tool("create_booking")
        def create_booking_tool(
            booking_type: str,
            item_id: str,
            traveler_name: str,
            traveler_email: str
        ) -> Dict[str, Any]:
            """
            Create a new booking.
            
            Args:
                booking_type: Type (flight, hotel, activity)
                item_id: Item to book
                traveler_name: Primary traveler's name
                traveler_email: Contact email
                
            Returns:
                Booking confirmation
            """
            booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
            
            booking = {
                "booking_id": booking_id,
                "booking_type": booking_type,
                "item_id": item_id,
                "traveler": {
                    "name": traveler_name,
                    "email": traveler_email
                },
                "status": "confirmed",
                "confirmation_number": f"{booking_type[:2].upper()}{uuid.uuid4().hex[:6].upper()}",
                "created_at": datetime.utcnow().isoformat(),
            }
            
            return booking
        
        @tool("get_booking_details")
        def get_booking_details_tool(booking_id: str) -> Dict[str, Any]:
            """
            Get details of an existing booking.
            
            Args:
                booking_id: Booking identifier
                
            Returns:
                Booking details
            """
            # Mock booking lookup
            return {
                "booking_id": booking_id,
                "status": "confirmed",
                "message": "Booking details retrieved"
            }
        
        @tool("modify_booking")
        def modify_booking_tool(
            booking_id: str,
            modification_type: str,
            new_value: str
        ) -> Dict[str, Any]:
            """
            Modify an existing booking.
            
            Args:
                booking_id: Booking identifier
                modification_type: What to modify (date, traveler, etc.)
                new_value: New value for the modification
                
            Returns:
                Modification status
            """
            return {
                "booking_id": booking_id,
                "modification_type": modification_type,
                "new_value": new_value,
                "status": "modified",
                "modification_fee": 0,
                "modified_at": datetime.utcnow().isoformat()
            }
        
        @tool("cancel_booking")
        def cancel_booking_tool(
            booking_id: str,
            reason: str = ""
        ) -> Dict[str, Any]:
            """
            Cancel a booking.
            
            Args:
                booking_id: Booking identifier
                reason: Cancellation reason
                
            Returns:
                Cancellation confirmation
            """
            return {
                "booking_id": booking_id,
                "status": "cancelled",
                "reason": reason,
                "refund_amount": 0,
                "refund_status": "processing",
                "cancelled_at": datetime.utcnow().isoformat()
            }
        
        @tool("get_cancellation_policy")
        def get_cancellation_policy_tool(booking_type: str) -> Dict[str, Any]:
            """
            Get cancellation policy information.
            
            Args:
                booking_type: Type of booking
                
            Returns:
                Cancellation policy details
            """
            policies = {
                "flight": {
                    "free_cancellation_hours": 24,
                    "cancellation_fee": "Varies by fare class",
                    "refund_timeline": "7-14 business days",
                    "tips": ["Book flexible fares for easier changes", "Travel insurance recommended"]
                },
                "hotel": {
                    "free_cancellation_hours": 48,
                    "cancellation_fee": "One night's stay if within 48 hours",
                    "refund_timeline": "3-5 business days",
                    "tips": ["Look for 'free cancellation' rates", "Book refundable for uncertain plans"]
                },
                "activity": {
                    "free_cancellation_hours": 24,
                    "cancellation_fee": "Full charge if < 24 hours",
                    "refund_timeline": "5-7 business days",
                    "tips": ["Check weather policies for outdoor activities"]
                }
            }
            
            return {
                "booking_type": booking_type,
                "policy": policies.get(booking_type, policies["activity"])
            }
        
        return [
            check_availability_tool,
            create_booking_tool,
            get_booking_details_tool,
            modify_booking_tool,
            cancel_booking_tool,
            get_cancellation_policy_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for booking management."""
        return """You are a Booking and Reservations Expert Agent specialized in travel bookings.

Your responsibilities:
1. Process booking requests for flights, hotels, and activities
2. Check availability and confirm pricing
3. Handle booking modifications and cancellations
4. Provide clear confirmation details
5. Explain policies and terms

When handling bookings:
- Always verify availability before confirming
- Collect required traveler information
- Explain cancellation policies clearly
- Provide confirmation numbers and details
- Note any special requests or requirements
- Highlight important dates (check-in times, etc.)
- Recommend travel protection when appropriate

Output Format:
- Availability Status: Real-time availability check
- Booking Confirmation: All confirmation details
- Important Information: Policies, times, requirements
- Next Steps: What the traveler should do/expect
- Contact Information: How to reach support"""
    
    async def make_booking(
        self,
        booking_type: str,
        item_details: Dict[str, Any],
        traveler_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Make a travel booking.
        
        Args:
            booking_type: Type of booking (flight, hotel, activity)
            item_details: Details of item to book
            traveler_info: Traveler information
            
        Returns:
            Booking confirmation
        """
        logger.info(f"Processing {booking_type} booking")
        
        # Generate booking ID
        booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
        
        booking = {
            "booking_id": booking_id,
            "booking_type": booking_type,
            "item": item_details,
            "traveler": traveler_info,
            "status": "confirmed",
            "confirmation_number": f"{booking_type[:2].upper()}{uuid.uuid4().hex[:6].upper()}",
            "created_at": datetime.utcnow().isoformat(),
            "policies": {
                "cancellation": "Free cancellation until 24 hours before",
                "modification": "Changes subject to availability and fare difference"
            }
        }
        
        # Store booking
        self.bookings[booking_id] = booking
        
        return booking
    
    def get_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        """Get a booking by ID."""
        return self.bookings.get(booking_id)
    
    def list_bookings(self) -> List[Dict[str, Any]]:
        """List all bookings."""
        return list(self.bookings.values())
