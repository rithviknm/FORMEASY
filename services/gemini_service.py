import google.generativeai as genai
from typing import Optional, Dict, List


class GeminiService:
    """Service class to handle Gemini API interactions"""
    
    def __init__(self, api_key: str):
        """
        Initialize the Gemini service with API key
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key
        self.model = None
        self._configure()
    
    def _configure(self):
        """Configure the Gemini API with the provided key"""
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("models/gemini-2.5-flash")
    
    def generate_form_fields(self, user_prompt: str) -> Dict[str, any]:
        """
        Generate form fields based on user prompt
        
        Args:
            user_prompt: User's description of the form needed
            
        Returns:
            Dictionary containing success status and generated fields or error message
        """
        try:
            full_prompt = self._build_prompt(user_prompt)
            response = self.model.generate_content(full_prompt)
            
            return {
                'success': True,
                'fields': response.text,
                'raw_response': response.text
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'fields': None
            }
    
    def _build_prompt(self, user_prompt: str) -> str:
        """
        Build the complete prompt with constraints
        
        Args:
            user_prompt: User's input prompt (may include title, purpose, audience)
            
        Returns:
            Complete formatted prompt for Gemini
        """
        return f"""{user_prompt}

Based on the above information, generate a comprehensive form with appropriate fields.

IMPORTANT INSTRUCTIONS:
- Provide 8-12 essential and important fields
- Focus on the most critical information needed for this form
- Consider the target audience and purpose when selecting fields
- Use appropriate data types for each field

Format each field as a numbered list in comma-separated format:
"field label, field description, field data type, validation rules, [enumerated values if dropdown/select]"

Example format:
1. Full Name, Enter your complete name, text, required min:2 max:50
2. Email Address, Your contact email, email, required
3. Country, Select your country, select, required, [USA, Canada, UK, India, Other]

Provide ONLY the numbered list of fields. Keep it concise and user-friendly."""
    
    def parse_fields(self, response_text: str) -> List[Dict[str, str]]:
        """
        Parse the response text into structured field data
        
        Args:
            response_text: Raw text response from Gemini
            
        Returns:
            List of dictionaries containing parsed field information
        """
        fields = []
        lines = response_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if line and line[0].isdigit():
                # Remove numbering
                parts = line.split('.', 1)
                if len(parts) > 1:
                    field_data = parts[1].strip()
                    fields.append({'raw': field_data})
        
        return fields