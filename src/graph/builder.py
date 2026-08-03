import networkx as nx
from typing import List, Dict, Any

def build_graph(papers: List[Dict[str, Any]]) -> Dict[str, List[Dict]]:
    """Build a knowledge graph from a list of papers."""
    G = nx.Graph()
    
    for paper in papers:
        paper_id = paper.get('id', f"paper_{hash(paper.get('title', ''))}")
        title = paper.get('title', 'Unknown Title')
        authors = paper.get('metadata', {}).get('authors', [])
        if isinstance(authors, str):
            authors = [authors]
        venue = paper.get('metadata', {}).get('venue', 'Unknown Venue')
        
        # Add paper node
        G.add_node(paper_id, label=title, group='paper')
        
        # Add author nodes and edges
        for author in authors:
            if author.strip():
                author_id = f"author_{hash(author.strip())}"
                G.add_node(author_id, label=author.strip(), group='author')
                G.add_edge(author_id, paper_id, label='wrote')
        
        # Add venue node and edge
        if venue:
            venue_id = f"venue_{hash(venue)}"
            G.add_node(venue_id, label=venue, group='venue')
            G.add_edge(paper_id, venue_id, label='published_in')
    
    # Convert to JSON-friendly format
    nodes = []
    for node, data in G.nodes(data=True):
        nodes.append({
            'id': node,
            'label': data.get('label', node),
            'group': data.get('group', 'unknown')
        })
    
    edges = []
    for u, v, data in G.edges(data=True):
        edges.append({
            'from': u,
            'to': v,
            'label': data.get('label', '')
        })
    
    return {'nodes': nodes, 'edges': edges}
