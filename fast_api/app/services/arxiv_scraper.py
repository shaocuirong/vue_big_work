import json
import random
import re
from typing import Optional

import feedparser
from sqlalchemy.orm import Session

from ..models import Paper, PaperRelation
from .ws_manager import manager

# arXiv category -> discipline mapping
CATEGORY_DISCIPLINE_MAP = {
    'cs.AI': 'Computer Science',
    'cs.CL': 'Computer Science',
    'cs.CV': 'Computer Science',
    'cs.LG': 'Computer Science',
    'cs.CR': 'Computer Science',
    'cs.DB': 'Computer Science',
    'cs.DC': 'Computer Science',
    'cs.DS': 'Computer Science',
    'cs.IR': 'Computer Science',
    'cs.NE': 'Computer Science',
    'cs.RO': 'Computer Science',
    'cs.SE': 'Computer Science',
    'stat.ML': 'Computer Science',
    'physics.astro-ph': 'Physics',
    'physics.cond-mat': 'Physics',
    'physics.gr-qc': 'Physics',
    'physics.hep-ex': 'Physics',
    'physics.hep-lat': 'Physics',
    'physics.hep-ph': 'Physics',
    'physics.hep-th': 'Physics',
    'physics.math-ph': 'Physics',
    'physics.nucl-ex': 'Physics',
    'physics.nucl-th': 'Physics',
    'physics.quant-ph': 'Physics',
    'q-bio.BM': 'Biology',
    'q-bio.CB': 'Biology',
    'q-bio.GN': 'Biology',
    'q-bio.MN': 'Biology',
    'q-bio.NC': 'Biology',
    'q-bio.OT': 'Biology',
    'q-bio.PE': 'Biology',
    'q-bio.QM': 'Biology',
    'q-bio.SC': 'Biology',
    'q-bio.TO': 'Biology',
    'math.AG': 'Mathematics',
    'math.AT': 'Mathematics',
    'math.AP': 'Mathematics',
    'math.CT': 'Mathematics',
    'math.CA': 'Mathematics',
    'math.CO': 'Mathematics',
    'math.AC': 'Mathematics',
    'math.DG': 'Mathematics',
    'math.DS': 'Mathematics',
    'math.FA': 'Mathematics',
    'math.GM': 'Mathematics',
    'math.GN': 'Mathematics',
    'math.GT': 'Mathematics',
    'math.GR': 'Mathematics',
    'math.HO': 'Mathematics',
    'math.IT': 'Mathematics',
    'math.KT': 'Mathematics',
    'math.LO': 'Mathematics',
    'math.MP': 'Mathematics',
    'math.MG': 'Mathematics',
    'math.NT': 'Mathematics',
    'math.NA': 'Mathematics',
    'math.OA': 'Mathematics',
    'math.OC': 'Mathematics',
    'math.PR': 'Mathematics',
    'math.RA': 'Mathematics',
    'math.RT': 'Mathematics',
    'math.SG': 'Mathematics',
    'math.SP': 'Mathematics',
    'math.ST': 'Mathematics',
}

# Stop words for keyword extraction
STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'can', 'shall', 'this', 'that',
    'these', 'those', 'it', 'its', 'we', 'they', 'them', 'our', 'their',
    'he', 'she', 'his', 'her', 'as', 'not', 'no', 'so', 'if', 'than',
    'then', 'also', 'just', 'about', 'into', 'over', 'after', 'before',
    'between', 'through', 'during', 'above', 'below', 'up', 'down', 'out',
    'off', 'under', 'again', 'further', 'here', 'there', 'each', 'all',
    'both', 'few', 'more', 'most', 'other', 'some', 'such', 'only', 'own',
    'same', 'which', 'who', 'whom', 'how', 'what', 'when', 'where', 'why',
    'very', 'too', 'using', 'based', 'new', 'novel', 'via',
}

ARXIV_CATEGORIES = [
    'cs.AI', 'cs.CL', 'cs.CV', 'cs.LG',
    'physics.quant-ph', 'physics.cond-mat',
    'q-bio.BM', 'q-bio.GN',
    'math.NA', 'math.CO',
]


def _map_category_to_discipline(categories: list[str]) -> str:
    """Map arXiv categories to one of our 7 disciplines. Returns the first match."""
    for cat in categories:
        cat = cat.strip()
        # Direct match
        if cat in CATEGORY_DISCIPLINE_MAP:
            return CATEGORY_DISCIPLINE_MAP[cat]
        # Prefix match (e.g., 'physics.anything' -> Physics)
        prefix = cat.split('.')[0] if '.' in cat else cat
        if prefix == 'cs':
            return 'Computer Science'
        elif prefix == 'physics':
            return 'Physics'
        elif prefix == 'math':
            return 'Mathematics'
        elif prefix == 'q-bio':
            return 'Biology'
    return 'Computer Science'  # default


def _extract_keywords(title: str, abstract: str) -> list[str]:
    """Extract keywords from title and abstract by word frequency."""
    text = f"{title} {abstract}".lower()
    # Remove special chars and split
    words = re.findall(r'[a-z]{3,}', text)
    # Filter stop words
    filtered = [w for w in words if w not in STOP_WORDS]
    # Count frequencies
    freq: dict[str, int] = {}
    for w in filtered:
        freq[w] = freq.get(w, 0) + 1
    # Sort by frequency, take top 8
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:8]]


def _arxiv_id_to_link(arxiv_id: str) -> str:
    return f'https://arxiv.org/abs/{arxiv_id}'


def _parse_authors(authors_xml) -> str:
    """Extract author names from feedparser author entries, returns comma-separated string."""
    names = []
    for author in authors_xml:
        name = author.get('name', '')
        if name:
            names.append(name)
    return ', '.join(names) if names else 'Unknown'


def fetch_arxiv_papers(db: Session) -> Optional[Paper]:
    """Fetch papers from arXiv API and insert one new paper, building relations.

    Returns the newly created Paper or None if no new paper was added.
    """
    categories_param = '+OR+'.join(f'cat:{c}' for c in ARXIV_CATEGORIES)
    url = (
        f'http://export.arxiv.org/api/query'
        f'?search_query={categories_param}'
        f'&start=0&max_results=20'
        f'&sortBy=submittedDate&sortOrder=descending'
    )

    try:
        feed = feedparser.parse(url)
    except Exception:
        return None

    entries = feed.entries
    if not entries:
        return None

    # Shuffle entries to get variety
    random.shuffle(entries)

    for entry in entries:
        arxiv_id = entry.get('id', '').replace('http://arxiv.org/abs/', '').replace('v1', '').replace('v2', '').replace('v3', '')
        link = entry.get('id', '')
        title = entry.get('title', '').strip().replace('\n', ' ')
        if not title:
            continue

        # Check for duplicate by title
        existing = db.query(Paper).filter(Paper.title == title).first()
        if existing:
            continue

        abstract = entry.get('summary', '').strip().replace('\n', ' ')
        authors = _parse_authors(entry.get('authors', []))

        # Parse year from published date
        published = entry.get('published', '')
        try:
            year = int(published[:4])
        except (ValueError, IndexError):
            year = 2026

        # Map discipline from arXiv categories
        tags = entry.get('tags', [])
        categories = [t.get('term', '') for t in tags]
        discipline = _map_category_to_discipline(categories)

        # Auto-extract keywords
        keywords_list = _extract_keywords(title, abstract)
        keywords = ', '.join(keywords_list)

        # Random importance 2-5
        importance = random.randint(2, 5)

        paper = Paper(
            title=title,
            authors=authors,
            discipline=discipline,
            abstract=abstract,
            keywords=keywords,
            year=year,
            link=link,
            importance=importance,
        )
        db.add(paper)
        db.commit()
        db.refresh(paper)

        # Build relations with existing papers
        _build_relations(db, paper, keywords_list, authors)

        return paper

    return None


def _build_relations(db: Session, new_paper: Paper, new_keywords: list[str], new_authors: str):
    """Build relations between new paper and existing papers."""
    existing_papers = db.query(Paper).filter(Paper.id != new_paper.id).all()
    new_keywords_set = set(new_keywords)
    new_authors_set = set(a.strip().lower() for a in new_authors.split(',') if a.strip())

    for existing in existing_papers:
        # Check shared_keywords: >=2 overlap
        if existing.keywords:
            existing_kw = set(k.strip().lower() for k in existing.keywords.split(',') if k.strip())
            overlap = new_keywords_set & existing_kw
            if len(overlap) >= 2:
                relation = PaperRelation(
                    source_paper_id=new_paper.id,
                    target_paper_id=existing.id,
                    relation_type='shared_keywords',
                    strength=min(len(overlap), 5),
                )
                db.add(relation)

        # Check shared_authors: any author name overlap
        if existing.authors:
            existing_authors_set = set(a.strip().lower() for a in existing.authors.split(',') if a.strip())
            if new_authors_set & existing_authors_set:
                relation = PaperRelation(
                    source_paper_id=new_paper.id,
                    target_paper_id=existing.id,
                    relation_type='shared_authors',
                    strength=1,
                )
                db.add(relation)

    db.commit()


async def generate_and_broadcast(db: Session):
    """Fetch a paper from arXiv, broadcast via WebSocket."""
    paper = fetch_arxiv_papers(db)
    if paper is None:
        return
    from ..schemas.paper import PaperResponse
    paper_data = PaperResponse.model_validate(paper).model_dump(mode='json')
    await manager.broadcast(json.dumps({
        'type': 'new_paper',
        'data': paper_data,
    }))
