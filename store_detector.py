"""
Store detection module for identifying retail stores from receipt text.
"""
import re
from typing import Optional, Dict, List


class StoreDetector:
    """Detects store names from OCR text using pattern matching."""
    
    # Store patterns - add more stores as needed
    STORE_PATTERNS = {
        'cvs': [
            r'cvs\s*pharmacy',
            r'cvs/pharmacy',
            r'cvs\s+#?\d+',
            r'\bcvs\b',
        ],
        'walgreens': [
            r'walgreens',
            r'wag\s+#?\d+',
        ],
        'walmart': [
            r'walmart',
            r'wal-mart',
            r'save\s+money.*live\s+better',
        ],
        'target': [
            r'target',
            r'expect\s+more.*pay\s+less',
        ],
        'whole_foods': [
            r'whole\s+foods',
            r'wfm',
        ],
        'trader_joes': [
            r'trader\s+joe',
        ],
        'costco': [
            r'costco',
            r'wholesale',
        ],
        'safeway': [
            r'safeway',
        ],
        'kroger': [
            r'kroger',
        ],
        'publix': [
            r'publix',
        ],
        'rite_aid': [
            r'rite\s+aid',
        ],
        'home_depot': [
            r'home\s+depot',
            r'the\s+home\s+depot',
        ],
        'lowes': [
            r"lowe'?s",
        ],
        'best_buy': [
            r'best\s+buy',
        ],
        'amazon': [
            r'amazon\.com',
            r'amazon',
        ],
        'starbucks': [
            r'starbucks',
        ],
        'mcdonalds': [
            r"mcdonald'?s",
            r"mc\s*donald'?s",
        ],
        'dunkin': [
            r'dunkin',
            r"dunkin'?\s*donuts",
        ],
    }
    
    def __init__(self):
        """Initialize the store detector with compiled regex patterns."""
        self.compiled_patterns: Dict[str, List[re.Pattern]] = {}
        for store, patterns in self.STORE_PATTERNS.items():
            self.compiled_patterns[store] = [
                re.compile(pattern, re.IGNORECASE) for pattern in patterns
            ]
    
    def detect_store(self, text: str) -> Optional[str]:
        """
        Detect store name from OCR text.
        
        Args:
            text: OCR extracted text from receipt
            
        Returns:
            Store name (normalized) or None if no store detected
        """
        if not text:
            return None
        
        # Clean text for better matching
        text = text.lower().strip()
        
        # Check each store's patterns
        matches = {}
        for store, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(text):
                    # Count matches for confidence scoring
                    matches[store] = matches.get(store, 0) + 1
        
        if not matches:
            return None
        
        # Return store with most pattern matches
        best_match = max(matches.items(), key=lambda x: x[1])
        return best_match[0]
    
    def get_store_display_name(self, store_key: Optional[str]) -> str:
        """
        Convert store key to display name.
        
        Args:
            store_key: Internal store key (e.g., 'cvs', 'trader_joes')
            
        Returns:
            Human-readable store name
        """
        if not store_key:
            return "Unknown"
        
        # Convert snake_case to Title Case
        return store_key.replace('_', ' ').title()
