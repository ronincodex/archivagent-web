from collections import Counter
from typing import List, Dict, Any

def get_year_trends(papers: List[Dict[str, Any]]) -> List[Dict[str, int]]:
    """Return year distribution from a list of papers."""
    years = []
    for paper in papers:
        year = paper.get('metadata', {}).get('year')
        if year and isinstance(year, int):
            years.append(year)
    
    counter = Counter(years)
    # Sort by year
    return [{'year': y, 'count': c} for y, c in sorted(counter.items())]
