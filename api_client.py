# api_client.py
import requests
import json
import logging
from typing import Dict, Any
from config import API_URL

logger = logging.getLogger(__name__)

def post_order(api_key: str, api_secret: str, order_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Posts the order to the specified API endpoint.
    
    Args:
        api_key: The API key for authentication
        api_secret: The API secret for authentication
        order_data: The order data to send
        
    Returns:
        Dictionary with success status and response data or error information
    """
    headers = {
        'api-key': api_key,
        'api-secret': api_secret,
        'Content-Type': 'application/json'
    }
    
    try:
        logger.info(f"Posting order to API: {API_URL}")
        logger.debug(f"Order data: {json.dumps(order_data, ensure_ascii=False)}")
        
        # IMPORTANT: Setting verify=False disables SSL certificate verification.
        # This is a security risk and should ONLY be used for development/testing
        # with servers that have self-signed or invalid certificates.
        # For production, you should remove `verify=False` and ensure your server
        # has a valid SSL certificate.
        response = requests.post(
            API_URL, 
            headers=headers, 
            data=json.dumps(order_data, ensure_ascii=False), 
            timeout=30,  # Increased timeout
            verify=False
        )
        
        logger.info(f"API Response Status: {response.status_code}")
        logger.debug(f"API Response Headers: {dict(response.headers)}")
        
        # Try to get response content
        try:
            response_json = response.json()
            logger.debug(f"API Response JSON: {response_json}")
        except json.JSONDecodeError:
            response_text = response.text
            logger.warning(f"API Response is not JSON: {response_text}")
            response_json = {"raw_response": response_text}
        
        # Check if the request was successful
        if response.status_code >= 200 and response.status_code < 300:
            return {
                "success": True, 
                "data": response_json,
                "status_code": response.status_code
            }
        else:
            # HTTP error (4xx, 5xx)
            error_message = f"HTTP {response.status_code}: {response.reason}"
            if response_json:
                error_message += f" - {response_json}"
            
            logger.error(f"API request failed: {error_message}")
            return {
                "success": False, 
                "error": error_message,
                "details": response_json,
                "status_code": response.status_code
            }
            
    except requests.exceptions.HTTPError as errh:
        error_msg = f"HTTP Error: {errh}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
        
    except requests.exceptions.ConnectionError as errc:
        error_msg = f"Connection Error: {errc}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
        
    except requests.exceptions.Timeout as errt:
        error_msg = f"Timeout Error: {errt}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
        
    except requests.exceptions.RequestException as err:
        error_msg = f"Request Error: {err}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}
        
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}

def test_api_connection(api_key: str, api_secret: str) -> Dict[str, Any]:
    """
    Test the API connection with the provided credentials.
    
    Args:
        api_key: The API key for authentication
        api_secret: The API secret for authentication
        
    Returns:
        Dictionary with success status and test result
    """
    headers = {
        'api-key': api_key,
        'api-secret': api_secret,
        'Content-Type': 'application/json'
    }
    
    try:
        logger.info("Testing API connection...")
        
        # Send a simple test request (you might need to adjust this based on your API)
        test_data = {"test": True}
        
        response = requests.post(
            API_URL,
            headers=headers,
            data=json.dumps(test_data),
            timeout=10,
            verify=False
        )
        
        if response.status_code == 200:
            return {"success": True, "message": "API connection successful"}
        else:
            return {
                "success": False, 
                "message": f"API connection failed: HTTP {response.status_code}"
            }
            
    except Exception as e:
        return {"success": False, "message": f"API connection failed: {str(e)}"}

def test_api_credentials(api_key: str, api_secret: str) -> Dict[str, Any]:
    """
    Test API credentials by making a simple API call.
    
    Args:
        api_key: The API key to test
        api_secret: The API secret to test
        
    Returns:
        Dictionary with success status and details
    """
    try:
        logger.info("Testing API credentials...")
        
        # Make a simple test request to check if credentials are valid
        # We'll use a simple endpoint or try to get merchant info
        test_url = "https://api.tryboxy.com/api/v1/merchants/profile"
        
        headers = {
            'api-key': api_key,
            'api-secret': api_secret,
            'Content-Type': 'application/json'
        }
        
        # Make a GET request to test credentials
        response = requests.get(
            test_url,
            headers=headers,
            timeout=30,
            verify=False  # Disable SSL verification for testing
        )
        
        logger.info(f"Test API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            logger.info("✅ API credentials are valid!")
            return {
                "success": True,
                "message": "API credentials are valid",
                "data": response.json()
            }
        elif response.status_code == 401:
            logger.error("❌ API credentials are invalid (401 Unauthorized)")
            return {
                "success": False,
                "error": "API credentials are invalid",
                "details": "The provided API key and secret are not valid"
            }
        elif response.status_code == 403:
            logger.error("❌ API credentials are forbidden (403 Forbidden)")
            return {
                "success": False,
                "error": "API credentials are forbidden",
                "details": "The provided API key and secret do not have sufficient permissions"
            }
        else:
            logger.error(f"❌ API test failed with status {response.status_code}")
            return {
                "success": False,
                "error": f"API test failed with status {response.status_code}",
                "details": response.text
            }
            
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection error while testing API credentials")
        return {
            "success": False,
            "error": "Connection error",
            "details": "Could not connect to the API server"
        }
    except requests.exceptions.Timeout:
        logger.error("❌ Timeout while testing API credentials")
        return {
            "success": False,
            "error": "Timeout error",
            "details": "Request timed out while testing API credentials"
        }
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Request error while testing API credentials: {e}")
        return {
            "success": False,
            "error": "Request error",
            "details": str(e)
        }
    except Exception as e:
        logger.error(f"❌ Unexpected error while testing API credentials: {e}")
        return {
            "success": False,
            "error": "Unexpected error",
            "details": str(e)
        }
