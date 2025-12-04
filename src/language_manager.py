"""
Language Manager - Manages supported languages and their codes.
Follows Single Responsibility Principle.
"""
from typing import Dict, List, Tuple
from enum import Enum


class Language(Enum):
    """Language enumeration for type safety."""
    ENGLISH = "en-US"
    HINDI = "hi-IN"
    BENGALI = "bn-IN"
    TAMIL = "ta-IN"
    TELUGU = "te-IN"
    MARATHI = "mr-IN"
    GUJARATI = "gu-IN"
    KANNADA = "kn-IN"
    MALAYALAM = "ml-IN"
    PUNJABI = "pa-IN"
    URDU = "ur-IN"
    ORIYA = "or-IN"


class LanguageManager:
    """
    Manages language codes and display names.
    Single Responsibility: Language management only.
    """
    
    # Language code to display name mapping
    LANGUAGE_NAMES: Dict[str, str] = {
        Language.ENGLISH.value: "English",
        Language.HINDI.value: "Hindi (हिंदी)",
        Language.BENGALI.value: "Bengali (বাংলা)",
        Language.TAMIL.value: "Tamil (தமிழ்)",
        Language.TELUGU.value: "Telugu (తెలుగు)",
        Language.MARATHI.value: "Marathi (मराठी)",
        Language.GUJARATI.value: "Gujarati (ગુજરાતી)",
        Language.KANNADA.value: "Kannada (ಕನ್ನಡ)",
        Language.MALAYALAM.value: "Malayalam (മലയാളം)",
        Language.PUNJABI.value: "Punjabi (ਪੰਜਾਬੀ)",
        Language.URDU.value: "Urdu (اردو)",
        Language.ORIYA.value: "Oriya (ଓଡ଼ିଆ)",
    }
    
    @classmethod
    def get_all_languages(cls) -> List[Tuple[str, str]]:
        """
        Returns list of (language_code, display_name) tuples.
        
        Returns:
            List of tuples containing language codes and their display names.
        """
        return [(code, name) for code, name in cls.LANGUAGE_NAMES.items()]
    
    @classmethod
    def get_language_name(cls, language_code: str) -> str:
        """
        Get display name for a language code.
        
        Args:
            language_code: Language code (e.g., 'en-US')
            
        Returns:
            Display name of the language
        """
        return cls.LANGUAGE_NAMES.get(language_code, language_code)
    
    @classmethod
    def is_supported(cls, language_code: str) -> bool:
        """
        Check if a language code is supported.
        
        Args:
            language_code: Language code to check
            
        Returns:
            True if supported, False otherwise
        """
        return language_code in cls.LANGUAGE_NAMES

