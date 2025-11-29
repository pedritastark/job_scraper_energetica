from dataclasses import dataclass
from typing import Optional

@dataclass
class JobOffer:
    title: str
    company: str
    location: str
    url: str
    source: str
    description: str = ""
    date_posted: Optional[str] = None
    relevance_score: int = 0
    salary: str = "Not specified"

    def to_dict(self):
        return {
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "url": self.url,
            "source": self.source,
            "description": self.description,
            "date_posted": self.date_posted,
            "relevance_score": self.relevance_score,
            "salary": self.salary
        }
