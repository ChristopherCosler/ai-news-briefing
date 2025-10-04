"""AI client for managing API configuration and model interactions."""

import os
import google.generativeai as genai
from dotenv import load_dotenv
from config import GEMINI_MODEL, API_KEY_ENV_VAR, USE_GEMINI_API_PROXY, GEMINI_API_PROXY_URL

class ApiKeyError(Exception):
    """Exception raised when API key is missing."""
    pass

class AIClient:
    """
    Handle AI API configuration and request management.
    """
    
    def __init__(self, web_mode=False):
        """
        Initialize the AI client and configure it.
        
        Args:
            web_mode: If True, throws exceptions instead of calling exit()
        """
        self.model = None
        self.configured = False
        self.web_mode = web_mode
        self.configure()
    
    def configure(self):
        """
        Configure API key and model.
        
        Raises:
            ApiKeyError: If no API key is found (in web mode)
            SystemExit: If no API key is found (in CLI mode)
        """
        load_dotenv()
        api_key = os.getenv(API_KEY_ENV_VAR)
        
        if not api_key:
            error_msg = f"ERROR: No API key found! Create a .env file with {API_KEY_ENV_VAR}=your_key_here"
            print(error_msg)
            
            if self.web_mode:
                raise ApiKeyError(error_msg)
            else:
                print(error_msg)
                exit()
        
        http_options = {}
        if USE_GEMINI_API_PROXY:
            if not GEMINI_API_PROXY_URL:
                raise ValueError("Proxy is enabled but no proxy URL is set in config.py")

            print(f"Using proxy for Gemini API: {GEMINI_API_PROXY_URL}")
            http_options = {
                'proxy': GEMINI_API_PROXY_URL
            }

        genai.configure(
            api_key=api_key,
            transport='rest',
            client_options=http_options
        )
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self.configured = True
        
    def generate_content(self, prompt):
        """
        Generate content using the AI model.
        
        Args:
            prompt: The prompt to send to the model
            
        Returns:
            Response from the model
            
        Raises:
            Exception: If API call fails
        """
        if not self.configured:
            self.configure()
            
        try:
            response = self.model.generate_content(prompt)
            return response
        except Exception as e:
            print(f"ERROR in AI generation: {e}")
            raise
