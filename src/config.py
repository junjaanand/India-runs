"""
Configuration: Job Description requirements, scoring weights, and thresholds.
Role: Senior AI Engineer (Founding Team) at Redrob AI
"""
from datetime import date

# === JOB DESCRIPTION PARSED REQUIREMENTS ===

JD_TITLE = "Senior AI Engineer — Founding Team"
JD_COMPANY = "Redrob AI"
JD_LOCATION = "Pune/Noida, India"
JD_EXP_RANGE = (5, 9)  # Preferred range
JD_EXP_HARD_MIN = 3     # Absolute minimum we'll consider
JD_EXP_HARD_MAX = 15    # Absolute maximum we'll consider

# --- Must-have skills (from JD "Things you absolutely need") ---
MUST_HAVE_SKILLS = {
    # Embeddings & retrieval
    "embeddings", "sentence-transformers", "sentence transformers", "bge", "e5",
    "embedding", "vector search", "vector retrieval", "dense retrieval",
    "semantic search", "retrieval", "information retrieval",
    # Vector DBs / hybrid search
    "pinecone", "weaviate", "qdrant", "milvus", "faiss", "opensearch",
    "elasticsearch", "vector database", "hybrid search", "annoy", "chromadb",
    # Python
    "python",
    # Ranking evaluation
    "ndcg", "mrr", "map", "ranking", "learning to rank", "learning-to-rank",
    "a/b testing", "ab testing", "evaluation",
}

# --- Nice-to-have skills ---
NICE_TO_HAVE_SKILLS = {
    "lora", "qlora", "peft", "fine-tuning", "fine tuning", "finetuning",
    "llm", "large language model", "transformer", "transformers",
    "hugging face", "huggingface", "hugging face transformers",
    "xgboost", "lightgbm", "catboost", "gradient boosting",
    "recommendation", "recommendation system", "recommendation engine",
    "nlp", "natural language processing", "text mining",
    "rag", "retrieval augmented generation",
    "langchain", "llamaindex",
    "bert", "gpt", "t5", "roberta",
    "mlops", "kubeflow", "mlflow", "bentoml", "weights & biases", "wandb",
    "docker", "kubernetes", "k8s",
    "distributed systems", "spark", "kafka",
    "tensorflow", "pytorch", "torch", "keras", "jax",
    "scikit-learn", "sklearn",
    "deep learning", "neural network", "neural networks",
    "cnn", "rnn", "lstm", "attention", "transformer architecture",
    "prompt engineering", "prompt design",
    "openai", "anthropic", "gemini api",
    "feature engineering", "statistical modeling",
    "aws", "gcp", "azure", "cloud",
}

# --- Career description keywords for production ML experience ---
PRODUCTION_ML_KEYWORDS = [
    "production", "deployed", "shipped", "scaled", "serving",
    "real users", "user-facing", "live traffic", "production-grade",
    "million users", "scale", "latency", "throughput", "SLA",
    "monitoring", "observability", "CI/CD", "pipeline",
    "A/B test", "experiment", "online evaluation",
    "microservice", "API", "REST", "endpoint",
]

RETRIEVAL_RANKING_KEYWORDS = [
    "embedding", "vector", "retrieval", "search", "ranking", "recommendation",
    "recsys", "recommender", "information retrieval", "IR",
    "NLP", "natural language", "text", "semantic",
    "candidate generation", "re-ranking", "reranking",
    "similarity", "cosine", "nearest neighbor", "ANN",
    "index", "indexing", "FAISS", "elasticsearch",
    "BM25", "TF-IDF", "tf-idf",
    "NDCG", "MRR", "MAP", "precision", "recall",
    "query", "document", "corpus",
    "fine-tun", "LoRA", "PEFT", "QLoRA",
    "LLM", "large language model", "GPT", "BERT", "transformer",
    "RAG", "retrieval augmented",
]

# --- Consulting companies (disqualifier if entire career) ---
CONSULTING_COMPANIES = {
    "tcs", "tata consultancy", "tata consultancy services",
    "infosys", "wipro", "accenture", "cognizant",
    "capgemini", "hcl", "hcl technologies",
    "tech mahindra", "mindtree", "mphasis", "l&t infotech",
    "ltimindtree", "persistent systems",
}

# --- Non-relevant titles (definitely not AI engineers) ---
NON_RELEVANT_TITLES = [
    "accountant", "accounting", "finance manager", "financial analyst",
    "marketing manager", "marketing director", "brand manager",
    "sales manager", "sales director", "sales executive", "sales representative",
    "hr manager", "hr director", "human resources",
    "content writer", "content manager", "copywriter",
    "civil engineer", "mechanical engineer", "chemical engineer",
    "electrical engineer",  # not software
    "operations manager", "supply chain", "logistics",
    "teacher", "professor",  # unless CS
    "receptionist", "administrative", "office manager",
    "graphic designer", "ui designer",  # unless ML-related
    "customer support", "customer service", "helpdesk",
    "legal", "lawyer", "attorney", "paralegal",
    "doctor", "nurse", "pharmacist", "medical",
    "chef", "cook", "hospitality",
    "driver", "delivery",
]

# --- Relevant titles (likely AI/ML/Data/Software engineers) ---
RELEVANT_TITLES = [
    "ai engineer", "ml engineer", "machine learning",
    "data scientist", "data engineer", "data analyst",
    "software engineer", "software developer", "backend engineer",
    "full stack", "fullstack", "platform engineer",
    "nlp engineer", "nlp scientist", "research engineer",
    "applied scientist", "research scientist",
    "devops", "sre", "infrastructure engineer",
    "qa engineer", "test engineer", "sdet",
    "tech lead", "engineering manager", "cto",
    "architect", "solutions architect",
    "python developer", "java developer",
]

# --- Preferred locations ---
PREFERRED_LOCATIONS = [
    "pune", "noida", "hyderabad", "mumbai", "delhi", "ncr",
    "gurgaon", "gurugram", "bangalore", "bengaluru", "chennai",
    "kolkata",
]

# === SCORING WEIGHTS ===

WEIGHTS = {
    "skill_match": 0.30,           # Core skills alignment
    "career_experience": 0.30,     # Production ML experience quality
    "career_description_match": 0.10,  # How well career descriptions match JD
    "education": 0.05,             # Institution tier + degree relevance
    "behavioral_reachability": 0.15,  # Can we actually hire them?
    "engagement": 0.05,            # Platform activity signals
    "github": 0.05,                # Open-source contribution
}

# === BEHAVIORAL MULTIPLIER SETTINGS ===

NOTICE_PERIOD_MULTIPLIERS = {
    30: 1.10,    # ≤30 days: preferred
    60: 1.00,    # 31-60 days: neutral
    90: 0.92,    # 61-90 days: slight penalty
    120: 0.85,   # 91-120 days: moderate penalty
    180: 0.80,   # 121-180 days: significant penalty
}

# Date for recency calculations
REFERENCE_DATE = date(2025, 6, 1)

# === HONEYPOT THRESHOLDS ===
HONEYPOT_FLAG_THRESHOLD = 2   # Number of impossible signals to flag as honeypot
MAX_HONEYPOT_RATE = 0.10       # Max 10% honeypots in top 100

# === EDUCATION TIER SCORES ===
TIER_SCORES = {
    "tier_1": 1.0,
    "tier_2": 0.75,
    "tier_3": 0.50,
    "tier_4": 0.30,
    "unknown": 0.40,
}

# === DEGREE RELEVANCE ===
RELEVANT_FIELDS = {
    "computer science", "data science", "artificial intelligence",
    "machine learning", "information technology", "computer engineering",
    "software engineering", "statistics", "mathematics", "applied mathematics",
    "computational linguistics", "information systems",
    "electronics", "electrical engineering",  # adjacent
}

ADVANCED_DEGREES = {"m.s.", "ms", "m.tech", "mtech", "m.e.", "me", "ph.d", "phd", "m.sc", "msc"}
