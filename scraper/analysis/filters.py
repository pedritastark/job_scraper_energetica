import re
from scraper.models import JobOffer

class ExperienceFilter:
    def filter(self, job: JobOffer) -> bool:
        # Normalize text
        text = (job.description + " " + job.title).lower()
        
        # Patterns for experience > 6 months
        # "X años de experiencia", "X years of experience"
        # "experiencia mínima de X años"
        
        # We want to exclude if we find "1 año", "2 años", "3 years", etc.
        # But allow "6 meses", "sin experiencia".
        
        # Regex to find years of experience
        # Matches "1 año", "2 years", "3 años", "10 years"
        # Be careful not to match "0 años" or "0-1 años" (which might be fine)
        # Simple heuristic: if we see a digit >= 1 followed by "año" or "year", exclude.
        
        patterns = [
            r"([1-9]|[1-9][0-9])\s*(años|years|año|year)",
            r"experiencia\s*(mínima|minima)?\s*de\s*([1-9]|[1-9][0-9])\s*(años|years)",
            r"more than ([1-9]) years",
            r"más de ([1-9]) años"
        ]
        
        # Map text numbers to digits
        number_words = {
            "un": 1, "uno": 1, "una": 1, "one": 1,
            "dos": 2, "two": 2,
            "tres": 3, "three": 3,
            "cuatro": 4, "four": 4,
            "cinco": 5, "five": 5,
            "seis": 6, "six": 6,
            "siete": 7, "seven": 7,
            "ocho": 8, "eight": 8,
            "nueve": 9, "nine": 9,
            "diez": 10, "ten": 10
        }
        
        # Check for text patterns: "dos años", "two years", "dos (2) años"
        # Regex to catch: (word) (optional number) (years)
        # e.g. "dos años", "dos (2) años", "two (2) years"
        
        # Create a regex group for all number words
        words_regex = "|".join(number_words.keys())
        text_pattern = fr"({words_regex})\s*(\(\d+\))?\s*(años|years|año|year)"
        
        match = re.search(text_pattern, text)
        if match:
            word = match.group(1)
            # If found, check value
            val = number_words.get(word, 0)
            if val >= 1:
                # Special case: "un año" (1 year) -> Reject (we want < 6 months)
                return False

        for pattern in patterns:
            if re.search(pattern, text):
                # Check if it says "0-1 años" or similar (range starting with 0 is ok)
                # But the regex ([1-9]) excludes 0.
                # What about "1-2 años"? That requires 1 year min. Exclude.
                return False
                
        return True

class IrrelevantRoleFilter:
    """Filters out jobs that are clearly for other professions."""
    
    FORBIDDEN_KEYWORDS = [
        "contaduría", "contador", "revisor fiscal", "tributaria", # Accounting
        "abogado", "jurídico", "derecho", "legal", # Law (unless energy regulation, handle carefully)
        "psicólogo", "psicología", "recursos humanos", "talento humano", # HR (unless HR systems)
        "enfermero", "enfermería", "médico", "salud ocupacional", # Health
        "odontólogo", "odontología",
        "gastronomía", "cocinero", "chef",
        "chofer", "conductor",
        "vendedor de tienda", "cajero",
        "control de gasto", "auditoría financiera" # Specific user complaint
    ]
    
    def filter(self, job: JobOffer) -> bool:
        text = (job.title + " " + job.description).lower()
        
        # Check title first (stricter)
        title_lower = job.title.lower()
        for kw in self.FORBIDDEN_KEYWORDS:
            # If the keyword is in the title, it's almost certainly irrelevant
            if kw in title_lower:
                return False
                
        # Check description (context matters, but for these specific professions, usually safe to exclude)
        # We'll be slightly more lenient in description to avoid false positives 
        # (e.g. "Support for legal team" might be an IT job).
        # But for "Contaduría pública", if it appears, it's likely a requirement.
        
        # Let's stick to Title + Description check for strong keywords
        for kw in self.FORBIDDEN_KEYWORDS:
            if kw in text:
                # Double check context? 
                # For now, strict filtering as requested.
                return False
                
        return True
