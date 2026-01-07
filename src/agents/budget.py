"""
Budget Agent for the Travel Agent Application.

This agent is responsible for optimizing travel packages within budget constraints.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.utils.logger import get_logger
from src.utils.formatters import format_price

logger = get_logger(__name__)


class BudgetOptimizationInput(BaseModel):
    """Input model for budget optimization."""
    total_budget: float = Field(description="Total trip budget")
    currency: str = Field(default="USD", description="Budget currency")
    priority: str = Field(default="balanced", description="Priority: flights, hotels, activities, or balanced")


class BudgetAgent(BaseAgent):
    """
    Agent specialized in optimizing travel packages within budget constraints.
    
    Capabilities:
    - Analyze travel costs and allocations
    - Optimize packages for best value
    - Find savings opportunities
    - Create budget breakdowns
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="BudgetAgent",
            description="Optimizes travel packages within budget constraints for maximum value",
            **kwargs
        )
    
    def _get_default_tools(self) -> List[BaseTool]:
        """Get budget optimization tools."""
        
        @tool("calculate_trip_cost")
        def calculate_trip_cost_tool(
            flight_cost: float,
            hotel_cost_per_night: float,
            nights: int,
            activity_budget_per_day: float = 100,
            food_budget_per_day: float = 75
        ) -> Dict[str, Any]:
            """
            Calculate total trip cost.
            
            Args:
                flight_cost: Round-trip flight cost
                hotel_cost_per_night: Nightly hotel rate
                nights: Number of nights
                activity_budget_per_day: Daily activity budget
                food_budget_per_day: Daily food budget
                
            Returns:
                Detailed cost breakdown
            """
            hotel_total = hotel_cost_per_night * nights
            activities_total = activity_budget_per_day * nights
            food_total = food_budget_per_day * nights
            
            total = flight_cost + hotel_total + activities_total + food_total
            
            return {
                "breakdown": {
                    "flights": flight_cost,
                    "accommodation": hotel_total,
                    "activities": activities_total,
                    "food_dining": food_total,
                },
                "total": total,
                "per_day_avg": total / max(nights, 1),
                "percentages": {
                    "flights": round(flight_cost / total * 100, 1) if total > 0 else 0,
                    "accommodation": round(hotel_total / total * 100, 1) if total > 0 else 0,
                    "activities": round(activities_total / total * 100, 1) if total > 0 else 0,
                    "food_dining": round(food_total / total * 100, 1) if total > 0 else 0,
                }
            }
        
        @tool("optimize_budget")
        def optimize_budget_tool(
            total_budget: float,
            nights: int,
            priority: str = "balanced"
        ) -> Dict[str, Any]:
            """
            Suggest optimal budget allocation.
            
            Args:
                total_budget: Total available budget
                nights: Number of nights
                priority: Priority area (flights, hotels, activities, balanced)
                
            Returns:
                Recommended budget allocation
            """
            allocations = {
                "balanced": {"flights": 0.30, "hotel": 0.35, "activities": 0.20, "food": 0.15},
                "flights": {"flights": 0.40, "hotel": 0.30, "activities": 0.15, "food": 0.15},
                "hotels": {"flights": 0.25, "hotel": 0.45, "activities": 0.15, "food": 0.15},
                "activities": {"flights": 0.25, "hotel": 0.30, "activities": 0.30, "food": 0.15},
            }
            
            alloc = allocations.get(priority, allocations["balanced"])
            
            return {
                "total_budget": total_budget,
                "nights": nights,
                "priority": priority,
                "recommended_allocation": {
                    "flights": round(total_budget * alloc["flights"], 2),
                    "hotel_per_night": round((total_budget * alloc["hotel"]) / max(nights, 1), 2),
                    "hotel_total": round(total_budget * alloc["hotel"], 2),
                    "activities_per_day": round((total_budget * alloc["activities"]) / max(nights, 1), 2),
                    "activities_total": round(total_budget * alloc["activities"], 2),
                    "food_per_day": round((total_budget * alloc["food"]) / max(nights, 1), 2),
                    "food_total": round(total_budget * alloc["food"], 2),
                }
            }
        
        @tool("find_savings")
        def find_savings_tool(
            destination: str,
            budget_level: str = "medium"
        ) -> Dict[str, Any]:
            """
            Find savings tips for a destination.
            
            Args:
                destination: Travel destination
                budget_level: Current budget level (budget, medium, luxury)
                
            Returns:
                Money-saving tips and alternatives
            """
            tips = {
                "general": [
                    "Book flights on Tuesdays for best prices",
                    "Use incognito mode when searching",
                    "Consider nearby airports for savings",
                    "Pack light to avoid baggage fees",
                    "Get travel credit cards for points",
                ],
                "accommodation": [
                    "Book directly with hotels for perks",
                    "Consider apartments for longer stays",
                    "Stay slightly outside city center",
                    "Travel in shoulder season",
                    "Look for hotel + flight packages",
                ],
                "activities": [
                    "Book free walking tours",
                    "Get city tourist passes for savings",
                    "Visit museums on free days",
                    "Eat where locals eat",
                    "Use public transportation",
                ],
            }
            
            return {
                "destination": destination,
                "budget_level": budget_level,
                "savings_tips": tips,
                "estimated_savings": "10-30% with these tips"
            }
        
        @tool("compare_package_value")
        def compare_package_value_tool(packages: str) -> Dict[str, Any]:
            """
            Compare value across different package options.
            
            Args:
                packages: JSON string of package options to compare
                
            Returns:
                Value comparison with recommendations
            """
            import json
            pkg_list = json.loads(packages) if isinstance(packages, str) else packages
            
            # Simplified value scoring
            for pkg in pkg_list:
                score = 0
                if pkg.get("direct_flight"):
                    score += 20
                if pkg.get("breakfast_included"):
                    score += 15
                if pkg.get("central_location"):
                    score += 20
                if pkg.get("free_cancellation"):
                    score += 15
                
                price_factor = 1000 / max(pkg.get("price", 1000), 1) * 30
                score += min(price_factor, 30)
                
                pkg["value_score"] = round(score, 1)
            
            return {
                "packages": sorted(pkg_list, key=lambda x: x.get("value_score", 0), reverse=True),
                "best_value": max(pkg_list, key=lambda x: x.get("value_score", 0)) if pkg_list else None
            }
        
        return [
            calculate_trip_cost_tool,
            optimize_budget_tool,
            find_savings_tool,
            compare_package_value_tool,
        ]
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for budget optimization."""
        return """You are a Budget Optimization Expert Agent specialized in maximizing travel value.

Your responsibilities:
1. Analyze travel costs and create budget breakdowns
2. Optimize package selections for best value
3. Find savings opportunities and alternatives
4. Balance quality with affordability
5. Provide transparent cost comparisons

When optimizing budgets:
- Consider total value, not just lowest price
- Factor in included amenities and services
- Account for hidden costs (fees, tips, transfers)
- Suggest trade-offs and alternatives
- Highlight best value options clearly
- Consider timing (shoulder season savings)
- Look for package deals and bundles

Output Format:
- Budget Breakdown: Detailed cost allocation
- Value Analysis: What you get for your money
- Savings Opportunities: Ways to reduce costs
- Recommendations: Best options within budget
- Trade-offs: What you gain/lose with different options"""
    
    async def optimize_package(
        self,
        budget: float,
        flights: List[Dict[str, Any]],
        hotels: List[Dict[str, Any]],
        activities: List[Dict[str, Any]],
        priority: str = "balanced"
    ) -> Dict[str, Any]:
        """
        Optimize a travel package within budget.
        
        Args:
            budget: Total budget
            flights: Available flight options
            hotels: Available hotel options
            activities: Available activities
            priority: Optimization priority
            
        Returns:
            Optimized package recommendation
        """
        logger.info(f"Optimizing package within ${budget} budget")
        
        task = f"""Optimize travel package within ${budget} budget.

Priority: {priority}

Available options:
- Flights: {len(flights)} options
- Hotels: {len(hotels)} options
- Activities: {len(activities)} options

Please:
1. Calculate optimal budget allocation
2. Select best value options from each category
3. Ensure total stays within budget
4. Identify any savings opportunities
5. Provide clear recommendations with reasoning"""
        
        result = await self.execute(task)
        
        # Simple optimization logic
        optimized = {
            "budget": budget,
            "priority": priority,
            "selected": {
                "flight": min(flights, key=lambda x: x.get("price", float("inf"))) if flights else None,
                "hotel": min(hotels, key=lambda x: x.get("price", float("inf"))) if hotels else None,
                "activities": sorted(activities, key=lambda x: x.get("price", 0))[:3] if activities else [],
            },
            "analysis": result.data if result.success else None,
            "optimized_at": datetime.utcnow().isoformat(),
        }
        
        # Calculate total
        total = 0
        if optimized["selected"]["flight"]:
            total += optimized["selected"]["flight"].get("price", 0)
        if optimized["selected"]["hotel"]:
            total += optimized["selected"]["hotel"].get("price", 0)
        for activity in optimized["selected"]["activities"]:
            total += activity.get("price", 0)
        
        optimized["estimated_total"] = total
        optimized["remaining_budget"] = budget - total
        optimized["within_budget"] = total <= budget
        
        return optimized
