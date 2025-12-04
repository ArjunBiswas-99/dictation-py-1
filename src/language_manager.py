"""
Language Manager Module.

This module manages supported languages and their codes for the dictation application.
It provides a centralized way to access language information and ensures consistency
across the application.

SOLID Principles:
- Single Responsibility: Manages language codes and names only
- Open/Closed: Can be extended with new languages without modifying existing code
"""
from typing import Dict, List, Tuple
from enum import Enum


class Language(Enum):
    """
    Language enumeration for type safety.
    
    Single Responsibility: Defines language constants only.
    
    This enum provides type-safe language code constants that can be used
    throughout the application to prevent typos and ensure consistency.
    """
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
    
    Single Responsibility: Language management and lookup only.
    
    This class provides a centralized repository for language information.
    It does not handle language selection UI, recognition, or any other concerns.
    
    Open/Closed Principle: New languages can be added by extending the
    LANGUAGE_NAMES dictionary without modifying existing methods.
    
    Attributes:
        LANGUAGE_NAMES: Dictionary mapping language codes to display names.
    """
    
    # Language code to display name mapping
    # Open/Closed: Add new languages here without modifying methods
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
        Get all supported languages as a list of tuples.
        
        Single Responsibility: Returns language data only.
        
        Returns:
            List of (language_code, display_name) tuples, sorted by code.
            Example: [("en-US", "English"), ("hi-IN", "Hindi (हिंदी)"), ...]
        """
        return [(code, name) for code, name in cls.LANGUAGE_NAMES.items()]
    
    @classmethod
    def get_language_name(cls, language_code: str) -> str:
        """
        Get display name for a given language code.
        
        Single Responsibility: Language name lookup only.
        
        Args:
            language_code: Language code (e.g., 'en-US', 'hi-IN').
            
        Returns:
            Display name of the language if found, otherwise returns
            the language_code itself as a fallback.
            
        Example:
            >>> LanguageManager.get_language_name("en-US")
            "English"
            >>> LanguageManager.get_language_name("hi-IN")
            "Hindi (हिंदी)"
        """
        return cls.LANGUAGE_NAMES.get(language_code, language_code)
    
    @classmethod
    def is_supported(cls, language_code: str) -> bool:
        """
        Check if a language code is supported by the application.
        
        Single Responsibility: Language validation only.
        
        Args:
            language_code: Language code to validate (e.g., 'en-US').
            
        Returns:
            True if the language code is supported, False otherwise.
            
        Example:
            >>> LanguageManager.is_supported("en-US")
            True
            >>> LanguageManager.is_supported("xx-XX")
            False
        """
        return language_code in cls.LANGUAGE_NAMES
