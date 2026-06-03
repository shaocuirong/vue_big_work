import random
import json
from sqlalchemy.orm import Session
from .ws_manager import manager

TITLES = [
    "Deep Learning Approaches for Natural Language Processing: A Comprehensive Survey",
    "Quantum Computing: From Theory to Practical Applications",
    "Advances in CRISPR Gene Editing Technology",
    "Climate Change Impact on Global Biodiversity: A Meta-Analysis",
    "Blockchain Technology in Supply Chain Management",
    "Advances in Fusion Energy Research: Tokamak Reactor Design",
    "Artificial Intelligence in Medical Diagnosis: Challenges and Opportunities",
    "The Role of Gut Microbiome in Human Health",
    "Neural Network Architecture Optimization for Edge Computing",
    "Sustainable Materials for Next-Generation Batteries",
    "Gravitational Wave Detection: Recent Observational Results",
    "Machine Learning for Drug Discovery and Development",
    "Social Media's Impact on Political Discourse: A Cross-Cultural Study",
    "Autonomous Vehicle Navigation Systems: Safety and Reliability",
    "CRISPR-Based Therapies for Genetic Disorders",
    "Renewable Energy Integration in Smart Grids",
    "Cognitive Neuroscience of Memory Formation",
    "Cybersecurity Threats in IoT Ecosystems",
    "Deep Reinforcement Learning for Robotic Control",
    "Ocean Acidification Effects on Marine Ecosystems",
    "Privacy-Preserving Machine Learning Techniques",
    "Advanced Materials for Aerospace Applications",
    "The Economics of Universal Basic Income: Evidence from Pilot Programs",
    "Protein Structure Prediction Using Deep Learning",
    "Edge Computing Architectures for 5G Networks",
    "Cultural Heritage Preservation Using Digital Technologies",
    "Synthetic Biology: Engineering Living Systems",
    "Dark Matter Detection: Latest Experimental Results",
    "Natural Language Understanding for Low-Resource Languages",
    "Biodegradable Polymers for Environmental Sustainability",
]

AUTHORS = [
    "Zhang Wei", "Li Hua", "Chen Ming", "Wang Fang", "Liu Yang",
    "Smith J.", "Johnson M.", "Brown R.", "Davis K.", "Wilson T.",
    "Kim Soo-Hyun", "Tanaka Yuki", "Patel A.", "Garcia M.", "Mueller H.",
    "Anderson P.", "Lee J.H.", "Kumar S.", "Park Min-Jun", "Zhao Lin",
]

KEYWORD_POOLS = {
    'Computer Science': ["machine learning", "deep learning", "neural networks", "NLP", "computer vision", "reinforcement learning", "data mining", "cloud computing", "edge computing", "blockchain"],
    'Physics': ["quantum mechanics", "relativity", "particle physics", "condensed matter", "optics", "thermodynamics", "electromagnetism", "nuclear physics", "astrophysics", "fluid dynamics"],
    'Biology': ["genetics", "cell biology", "molecular biology", "ecology", "evolution", "microbiology", "neuroscience", "immunology", "bioinformatics", "physiology"],
    'Chemistry': ["organic chemistry", "inorganic chemistry", "physical chemistry", "analytical chemistry", "polymer science", "catalysis", "electrochemistry", "spectroscopy", "biochemistry", "materials chemistry"],
    'Mathematics': ["algebra", "topology", "number theory", "probability", "statistics", "optimization", "graph theory", "differential equations", "numerical analysis", "category theory"],
    'Humanities': ["philosophy", "history", "linguistics", "literature", "cultural studies", "anthropology", "sociology", "psychology", "archaeology", "political science"],
    'Engineering': ["robotics", "control systems", "signal processing", "mechanical design", "thermal engineering", "structural engineering", "circuit design", "power systems", "manufacturing", "transportation"],
}


def generate_paper(db: Session):
    discipline = random.choice(list(KEYWORD_POOLS.keys()))
    title = random.choice(TITLES)
    keywords = random.sample(KEYWORD_POOLS[discipline], k=random.randint(2, 5))
    author_count = random.randint(1, 4)
    authors = ', '.join(random.sample(AUTHORS, k=author_count))

    from ..models import Paper
    paper = Paper(
        title=title,
        authors=authors,
        discipline=discipline,
        abstract=f"This paper presents a comprehensive study on {title.lower()}. We analyze recent advances and propose new methodologies for addressing key challenges in this domain.",
        keywords=', '.join(keywords),
        year=random.randint(2020, 2026),
        link=f"https://doi.org/10.1234/example.{random.randint(10000, 99999)}",
        importance=random.randint(1, 5),
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper


async def generate_and_broadcast(db: Session):
    paper = generate_paper(db)
    from ..schemas.paper import PaperResponse
    paper_data = PaperResponse.model_validate(paper).model_dump(mode='json')
    await manager.broadcast(json.dumps({
        'type': 'new_paper',
        'data': paper_data,
    }))
