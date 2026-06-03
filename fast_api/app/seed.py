"""Seed script: populate initial data for the knowledge star map."""
import random
from sqlalchemy.orm import Session
from .database import engine, SessionLocal, Base
from .models import Paper, User, Bookmark, ReadingNote, ConceptNode, ConceptRelation, PaperRelation, DISCIPLINES, PAPER_RELATION_TYPES

PAPER_DATA = [
    {"title": "Attention Is All You Need", "authors": "Vaswani A., Shazeer N., Parmar N.", "discipline": "Computer Science", "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms.", "keywords": "transformer, attention, NLP, deep learning", "year": 2017, "importance": 5},
    {"title": "Deep Residual Learning for Image Recognition", "authors": "He K., Zhang X., Ren S.", "discipline": "Computer Science", "abstract": "Deeper neural networks are more difficult to train. We present a residual learning framework to ease the training of networks that are substantially deeper.", "keywords": "ResNet, deep learning, computer vision, CNN", "year": 2016, "importance": 5},
    {"title": "Quantum Error Correction: A Comprehensive Review", "authors": "Nielsen M., Chuang I.", "discipline": "Physics", "abstract": "Quantum error correction is essential for building reliable quantum computers. This review covers the theoretical foundations and recent experimental advances.", "keywords": "quantum computing, error correction, qubit, quantum information", "year": 2023, "importance": 4},
    {"title": "CRISPR-Cas9: Mechanisms and Applications", "authors": "Doudna J., Charpentier E.", "discipline": "Biology", "abstract": "The CRISPR-Cas9 system has revolutionized genome editing. This paper reviews the molecular mechanisms and discusses therapeutic applications.", "keywords": "CRISPR, gene editing, molecular biology, genetics", "year": 2020, "importance": 5},
    {"title": "Graph Neural Networks: A Review of Methods and Applications", "authors": "Zhou J., Cui G.", "discipline": "Computer Science", "abstract": "Graph neural networks provide a powerful framework for learning on graph-structured data. We survey the major GNN variants and their applications.", "keywords": "GNN, graph neural networks, representation learning", "year": 2020, "importance": 4},
    {"title": "Climate Feedbacks and Tipping Points", "authors": "Lenton T., Rockstrom J.", "discipline": "Chemistry", "abstract": "Analysis of climate feedback loops and potential tipping points in the Earth system, with implications for policy-making.", "keywords": "climate change, feedback loops, tipping points, atmospheric chemistry", "year": 2019, "importance": 4},
    {"title": "The Poincare Conjecture: Proof and Implications", "authors": "Perelman G.", "discipline": "Mathematics", "abstract": "The proof of the Poincare conjecture represents a major milestone in topology. We present a detailed exposition of the Ricci flow approach.", "keywords": "topology, Ricci flow, three-manifolds, geometry", "year": 2003, "importance": 5},
    {"title": "Representation Learning with Contrastive Predictive Coding", "authors": "van den Oord A., Li Y.", "discipline": "Computer Science", "abstract": "We propose Contrastive Predictive Coding, a universal unsupervised learning approach to extract useful representations from high-dimensional data.", "keywords": "contrastive learning, unsupervised learning, representation", "year": 2018, "importance": 4},
    {"title": "Quantum Supremacy Using a Programmable Superconducting Processor", "authors": "Arute F., Arya K.", "discipline": "Physics", "abstract": "We demonstrate quantum supremacy using a 53-qubit processor, performing a computation in 200 seconds that would take a classical supercomputer 10,000 years.", "keywords": "quantum supremacy, superconducting qubit, Google Sycamore", "year": 2019, "importance": 5},
    {"title": "The Human Cell Atlas: From Vision to Reality", "authors": "Regev A., Teichmann S.", "discipline": "Biology", "abstract": "The Human Cell Atlas aims to create comprehensive reference maps of all human cells as a basis for understanding human health and disease.", "keywords": "cell atlas, single-cell genomics, systems biology", "year": 2017, "importance": 4},
    {"title": "Lithium-Sulfur Batteries: Challenges and Prospects", "authors": "Bruce P., Freunberger S.", "discipline": "Chemistry", "abstract": "Li-S batteries offer high theoretical energy density. We review progress in cathode design, electrolyte optimization, and lithium anode protection.", "keywords": "lithium-sulfur, battery, energy storage, electrochemistry", "year": 2021, "importance": 3},
    {"title": "Riemann Hypothesis: Recent Progress", "authors": "Soundararajan K.", "discipline": "Mathematics", "abstract": "A survey of recent results related to the Riemann Hypothesis, including advances in random matrix theory approaches and computational verification.", "keywords": "Riemann hypothesis, number theory, zeta function, prime numbers", "year": 2022, "importance": 4},
    {"title": "Digital Humanities and Text Mining Methods", "authors": "Wang Fang, Chen Ming", "discipline": "Humanities", "abstract": "We explore how computational text mining methods can reveal new insights in literary analysis and historical research.", "keywords": "digital humanities, text mining, computational linguistics", "year": 2021, "importance": 3},
    {"title": "Self-Driving Cars: A Systematic Review", "authors": "Badue C., Guidolini R.", "discipline": "Engineering", "abstract": "Comprehensive review of autonomous vehicle systems architecture, covering perception, planning, and control subsystems.", "keywords": "autonomous driving, perception, path planning, control systems", "year": 2021, "importance": 4},
    {"title": "Electrocatalysis for Renewable Energy Conversion", "authors": "Seh Z., Kibsgaard J.", "discipline": "Chemistry", "abstract": "Review of electrocatalyst development for water splitting, CO2 reduction, and nitrogen reduction reactions.", "keywords": "electrocatalysis, water splitting, CO2 reduction, renewable energy", "year": 2017, "importance": 4},
    {"title": "The Cultural Evolution of Language", "authors": "Kirby S., Smith K.", "discipline": "Humanities", "abstract": "Experimental and computational models show how language structure emerges from cultural transmission rather than innate biological constraints.", "keywords": "language evolution, cultural transmission, linguistics", "year": 2007, "importance": 4},
    {"title": "Topological Insulators and Superconductors", "authors": "Qi X., Zhang S.", "discipline": "Physics", "abstract": "Review of topological insulators, topological superconductors, and their potential applications in quantum computing.", "keywords": "topological insulator, Majorana fermion, condensed matter", "year": 2011, "importance": 5},
    {"title": "Soft Robotics: Design and Applications", "authors": "Rus D., Tolley M.", "discipline": "Engineering", "abstract": "Soft robots made from compliant materials offer advantages in adaptability and safety for human-robot interaction.", "keywords": "soft robotics, compliant mechanisms, biomedical robots", "year": 2015, "importance": 3},
    {"title": "Generative Adversarial Networks", "authors": "Goodfellow I., Pouget-Abadie J.", "discipline": "Computer Science", "abstract": "We propose a new framework for estimating generative models via an adversarial process, in which we simultaneously train two models.", "keywords": "GAN, generative models, adversarial training, deep learning", "year": 2014, "importance": 5},
    {"title": "The Large Hadron Collider: Results and Future", "authors": "Evans L., Bryant P.", "discipline": "Physics", "abstract": "Overview of LHC design, the Higgs boson discovery, and prospects for physics beyond the Standard Model in the high-luminosity era.", "keywords": "LHC, Higgs boson, particle physics, Standard Model", "year": 2008, "importance": 5},
    {"title": "Organoids: Modeling Development and Disease", "authors": "Lancaster M., Knoblich J.", "discipline": "Biology", "abstract": "Organoid culture systems recapitulate organ development in vitro, providing new models for disease research and drug screening.", "keywords": "organoids, stem cells, disease modeling, regenerative medicine", "year": 2014, "importance": 4},
    {"title": "Langlands Program: Recent Developments", "authors": "Arthur J.", "discipline": "Mathematics", "abstract": "The Langlands program connects number theory and representation theory. Recent work has established key cases of functoriality.", "keywords": "Langlands program, automorphic forms, Galois representations", "year": 2015, "importance": 4},
    {"title": "3D Printing of Continuous Fiber Composites", "authors": "Tian X., Liu T.", "discipline": "Engineering", "abstract": "Advances in additive manufacturing of continuous fiber-reinforced polymer composites for aerospace and automotive applications.", "keywords": "3D printing, composites, additive manufacturing, aerospace", "year": 2020, "importance": 3},
    {"title": "Epigenetics and Environmental Memory", "authors": "Allis C., Jenuwein T.", "discipline": "Biology", "abstract": "Epigenetic mechanisms mediate cellular memory of environmental exposures. We review histone modifications and DNA methylation dynamics.", "keywords": "epigenetics, DNA methylation, histone modification, chromatin", "year": 2016, "importance": 4},
    {"title": "Deep Learning for Molecular Design", "authors": "Gomez-Bombarelli R., Wei J.", "discipline": "Chemistry", "abstract": "Neural network models for de novo molecular design, using variational autoencoders and reinforcement learning to optimize chemical properties.", "keywords": "molecular design, deep learning, cheminformatics, drug discovery", "year": 2018, "importance": 3},
]

CONCEPT_DATA = {
    'Computer Science': [
        ("Machine Learning", "A subset of artificial intelligence that enables systems to learn from data.", 5),
        ("Neural Networks", "Computing systems inspired by biological neural networks.", 5),
        ("Algorithms", "Step-by-step procedures for calculations and data processing.", 5),
        ("Data Structures", "Specialized formats for organizing, processing, and storing data.", 4),
        ("Natural Language Processing", "AI field focused on interaction between computers and human language.", 4),
        ("Computer Vision", "Field enabling computers to derive information from visual inputs.", 4),
        ("Operating Systems", "Software that manages computer hardware and software resources.", 3),
        ("Databases", "Organized collections of structured information or data.", 4),
        ("Software Engineering", "Systematic application of engineering approaches to software development.", 3),
        ("Cryptography", "Practice and study of secure communication techniques.", 3),
    ],
    'Physics': [
        ("Quantum Mechanics", "Fundamental theory describing nature at the atomic and subatomic scale.", 5),
        ("General Relativity", "Einstein's geometric theory of gravitation.", 5),
        ("Thermodynamics", "Branch of physics dealing with heat and temperature relations.", 4),
        ("Electromagnetism", "Study of electromagnetic force interactions.", 4),
        ("Particle Physics", "Study of fundamental particles and forces.", 4),
        ("Condensed Matter", "Study of macroscopic and microscopic physical properties of matter.", 3),
        ("Nuclear Physics", "Study of atomic nuclei and their constituents.", 3),
        ("Optics", "Study of light behavior and properties.", 3),
    ],
    'Biology': [
        ("Genetics", "Study of genes, genetic variation, and heredity in organisms.", 5),
        ("Cell Biology", "Study of cell structure and function.", 5),
        ("Evolution", "Process of change in heritable characteristics over generations.", 5),
        ("Molecular Biology", "Study of molecular basis of biological activity.", 4),
        ("Ecology", "Study of relationships between organisms and their environment.", 4),
        ("Neuroscience", "Scientific study of the nervous system.", 4),
        ("Microbiology", "Study of microscopic organisms.", 3),
        ("Immunology", "Study of the immune system.", 3),
    ],
    'Chemistry': [
        ("Organic Chemistry", "Study of structure, properties, and reactions of organic compounds.", 5),
        ("Polymer Science", "Study of polymers, their synthesis, structure, and properties.", 3),
        ("Catalysis", "Process of increasing the rate of a chemical reaction.", 4),
        ("Analytical Chemistry", "Science of obtaining and processing chemical information.", 3),
        ("Electrochemistry", "Study of chemical processes that cause electron movement.", 3),
        ("Biochemistry", "Study of chemical processes within living organisms.", 4),
    ],
    'Mathematics': [
        ("Topology", "Study of geometric properties preserved under continuous deformations.", 4),
        ("Number Theory", "Study of integers and integer-valued functions.", 5),
        ("Linear Algebra", "Study of vectors, vector spaces, and linear mappings.", 5),
        ("Probability Theory", "Mathematical framework for quantifying uncertainty.", 4),
        ("Differential Geometry", "Study of geometry using differential calculus.", 4),
        ("Graph Theory", "Study of graphs as mathematical structures.", 3),
        ("Abstract Algebra", "Study of algebraic structures like groups, rings, and fields.", 3),
    ],
    'Humanities': [
        ("Philosophy", "Study of fundamental questions about existence, knowledge, and values.", 5),
        ("Linguistics", "Scientific study of language and its structure.", 4),
        ("Cultural Studies", "Analysis of cultural practices and their meanings.", 3),
        ("Archaeology", "Study of human activity through material culture recovery.", 3),
        ("Sociology", "Study of society, social relationships, and institutions.", 4),
        ("Psychology", "Scientific study of mind and behavior.", 4),
    ],
    'Engineering': [
        ("Control Systems", "Systems that manage, command, and regulate other devices.", 4),
        ("Signal Processing", "Analysis and manipulation of signals.", 4),
        ("Robotics", "Design, construction, and operation of robots.", 4),
        ("Thermal Engineering", "Engineering of heating and cooling systems.", 3),
        ("Structural Engineering", "Design of load-resisting structural systems.", 3),
        ("Power Systems", "Networks delivering electrical energy.", 3),
    ],
}


def seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    if db.query(Paper).count() > 0:
        print('Database already seeded. Skipping.')
        db.close()
        return

    # Create a test user
    user = User(username='demo', email='demo@example.com', password_hash='hashed_demo_password')
    db.add(user)
    db.flush()

    for p in PAPER_DATA:
        db.add(Paper(**p))
    db.flush()

    for discipline, concepts in CONCEPT_DATA.items():
        nodes = []
        for name, desc, imp in concepts:
            node = ConceptNode(name=name, discipline=discipline, description=desc, importance=imp)
            db.add(node)
            nodes.append(node)
        db.flush()

        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                if random.random() < 0.25:
                    rel_type = random.choice(['prerequisite', 'related', 'derived_from'])
                    db.add(ConceptRelation(source_id=nodes[i].id, target_id=nodes[j].id, relation_type=rel_type))

    # Resolve paper IDs by querying titles to avoid hardcoded IDs
    paper_lookup = {p.title: p.id for p in db.query(Paper).all()}

    # Create bookmarks for the test user
    db.add(Bookmark(paper_id=paper_lookup['Attention Is All You Need'], user_id=user.id, mastery_level='mastered', progress=100))
    db.add(Bookmark(paper_id=paper_lookup['Deep Residual Learning for Image Recognition'], user_id=user.id, mastery_level='reading', progress=40))
    db.add(ReadingNote(paper_id=paper_lookup['Attention Is All You Need'], user_id=user.id, content="Transformer architecture is fundamentally changing NLP and beyond. The self-attention mechanism is elegant and efficient."))
    db.add(ReadingNote(paper_id=paper_lookup['Deep Residual Learning for Image Recognition'], user_id=user.id, content="ResNet's skip connections solved the vanishing gradient problem in very deep networks."))

    seeded_username = user.username  # capture before commit expires attributes

    # Create some paper relations
    paper_relations = [
        (paper_lookup['Attention Is All You Need'], paper_lookup['Deep Residual Learning for Image Recognition'], 'citation', 3),
        (paper_lookup['Attention Is All You Need'], paper_lookup['Quantum Error Correction: A Comprehensive Review'], 'shared_keywords', 2),
        (paper_lookup['Deep Residual Learning for Image Recognition'], paper_lookup['CRISPR-Cas9: Mechanisms and Applications'], 'shared_keywords', 1),
        (paper_lookup['Quantum Error Correction: A Comprehensive Review'], paper_lookup['Graph Neural Networks: A Review of Methods and Applications'], 'citation', 2),
    ]
    for src, tgt, rel_type, strength in paper_relations:
        db.add(PaperRelation(source_paper_id=src, target_paper_id=tgt, relation_type=rel_type, strength=strength))

    db.commit()
    db.close()
    print(f'Seeded {len(PAPER_DATA)} papers, {sum(len(c) for c in CONCEPT_DATA.values())} concept nodes, and test user "{seeded_username}".')


if __name__ == '__main__':
    seed()
