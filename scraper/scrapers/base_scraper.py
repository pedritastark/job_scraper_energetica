from abc import ABC, abstractmethod
from typing import List
from ..models import JobOffer

class BaseScraper(ABC):
    def __init__(self, headless: bool = True):
        self.headless = headless

    @abstractmethod
    def search_jobs(self, query: str, location: str) -> List[JobOffer]:
        """
        Search for jobs on the specific platform.
        """
        pass
