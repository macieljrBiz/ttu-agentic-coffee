"""
Azure OpenAI Service Module
Handles AI-powered recommendations using Azure OpenAI with Managed Identity
"""

import os
import json
from typing import List, Dict, Optional
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider


class AzureOpenAIService:
    """Service class for Azure OpenAI interactions"""
    
    def __init__(self):
        """Initialize Azure OpenAI client with managed identity or API key"""
        self.endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.deployment_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        self.api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-08-01-preview')
        self.auth_method = os.getenv('AZURE_OPENAI_AUTH_METHOD', 'managed_identity')
        
        if not self.endpoint or not self.deployment_name:
            raise ValueError("Azure OpenAI endpoint and deployment name must be configured in .env file")
        
        # Initialize client based on authentication method
        if self.auth_method == 'managed_identity':
            # Use managed identity authentication
            token_provider = get_bearer_token_provider(
                DefaultAzureCredential(),
                "https://cognitiveservices.azure.com/.default"
            )
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                azure_ad_token_provider=token_provider,
                api_version=self.api_version
            )
        else:
            # Use API key authentication
            api_key = os.getenv('AZURE_OPENAI_API_KEY')
            if not api_key:
                raise ValueError("AZURE_OPENAI_API_KEY must be set when using api_key authentication")
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                api_key=api_key,
                api_version=self.api_version
            )
    
    def generate_order_recommendation(
        self,
        user_profile: Dict,
        recent_orders: List[Dict],
        available_products: List[Dict]
    ) -> Optional[str]:
        """
        Generate personalized order recommendation based on user profile and history
        
        Args:
            user_profile: Dictionary containing user information (username, email, etc.)
            recent_orders: List of recent orders with items
            available_products: List of available products in catalog
            
        Returns:
            AI-generated recommendation text or None if generation fails
        """
        try:
            # Build context from user's order history
            order_history = self._build_order_history_context(recent_orders)
            product_catalog = self._build_product_catalog_context(available_products)
            
            # Create system prompt
            system_prompt = """You are a helpful coffee and tea expert assistant for Contoso Coffee & Tea. 
Your role is to provide personalized product recommendations based on the customer's purchase history and preferences.
Be friendly, concise, and enthusiastic about helping customers discover great coffee and tea products.
Keep recommendations to 2-3 sentences maximum."""
            
            # Create user prompt
            user_prompt = f"""Customer: {user_profile.get('username', 'Valued Customer')}

Recent Purchase History:
{order_history}

Available Products:
{product_catalog}

Based on this customer's purchase history, provide a warm, personalized recommendation for their next order. 
Suggest 1-2 specific products they might enjoy and briefly explain why based on their previous purchases.
If they haven't ordered before, suggest popular items for someone new to specialty coffee and tea."""
            
            # Call Azure OpenAI
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=200,
                top_p=0.95
            )
            
            recommendation = response.choices[0].message.content.strip()
            return recommendation
            
        except Exception as e:
            print(f"Error generating recommendation: {str(e)}")
            return None
    
    def _build_order_history_context(self, orders: List[Dict]) -> str:
        """Build a text summary of order history"""
        if not orders:
            return "No previous orders"
        
        history_items = []
        for order in orders[:3]:  # Last 3 orders
            items = order.get('items', [])
            item_names = [item.get('name', 'Unknown') for item in items]
            history_items.append(f"- Order #{order.get('id')}: {', '.join(item_names)}")
        
        return "\n".join(history_items) if history_items else "No previous orders"
    
    def _build_product_catalog_context(self, products: List[Dict]) -> str:
        """Build a text summary of available products"""
        if not products:
            return "No products available"
        
        # Group by category
        categories = {}
        for product in products:
            category = product.get('category', 'other')
            if category not in categories:
                categories[category] = []
            categories[category].append(f"{product.get('name')} (${product.get('price', 0):.2f})")
        
        # Format as text
        catalog_text = []
        for category, items in categories.items():
            catalog_text.append(f"{category.upper()}: {', '.join(items[:5])}")  # Limit to 5 per category
        
        return "\n".join(catalog_text)


# Global instance (will be initialized when needed)
_azure_openai_service = None


def get_azure_openai_service() -> Optional[AzureOpenAIService]:
    """Get or create the Azure OpenAI service instance"""
    global _azure_openai_service
    
    try:
        if _azure_openai_service is None:
            _azure_openai_service = AzureOpenAIService()
        return _azure_openai_service
    except Exception as e:
        print(f"Failed to initialize Azure OpenAI service: {str(e)}")
        return None
