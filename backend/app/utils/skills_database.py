"""
Comprehensive skills database for resume parsing and job matching
"""

TECH_SKILLS = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php", 
    "swift", "kotlin", "go", "rust", "scala", "r", "matlab", "perl", "bash",
    "powershell", "dart", "objective-c", "vb.net", "groovy", "lua", "haskell",
    
    # Web Development
    "html", "css", "react", "angular", "vue.js", "vue", "node.js", "express",
    "django", "flask", "fastapi", "spring", "asp.net", "laravel", "rails",
    "next.js", "nuxt.js", "gatsby", "svelte", "jquery", "bootstrap", "tailwind",
    "sass", "less", "webpack", "vite", "parcel",
    
    # Mobile Development
    "react native", "flutter", "android", "ios", "xamarin", "ionic", "cordova",
    
    # Databases
    "sql", "postgresql", "mysql", "mongodb", "oracle", "redis", "cassandra",
    "elasticsearch", "dynamodb", "firebase", "mariadb", "sqlite", "neo4j",
    "couchdb", "influxdb", "snowflake", "bigquery",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "gitlab ci",
    "github actions", "terraform", "ansible", "chef", "puppet", "circleci",
    "travis ci", "cloud formation", "helm", "istio", "prometheus", "grafana",
    
    # Data Science & ML
    "machine learning", "deep learning", "tensorflow", "pytorch", "keras",
    "scikit-learn", "pandas", "numpy", "scipy", "matplotlib", "seaborn",
    "nlp", "computer vision", "opencv", "yolo", "bert", "gpt", "transformers",
    "xgboost", "lightgbm", "catboost", "spark", "hadoop", "kafka", "airflow",
    
    # Tools & Platforms
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
    "vscode", "intellij", "eclipse", "postman", "swagger", "figma", "adobe xd",
    
    # Frameworks & Libraries
    "spring boot", "hibernate", ".net core", "entity framework", "redux",
    "mobx", "rxjs", "graphql", "rest api", "soap", "microservices", "grpc",
    
    # Testing
    "jest", "mocha", "pytest", "junit", "selenium", "cypress", "playwright",
    "puppeteer", "testng", "cucumber", "jasmine", "karma",
    
    # Methodologies
    "agile", "scrum", "kanban", "waterfall", "devops", "ci/cd", "tdd", "bdd",
    "pair programming", "code review",
    
    # Soft Skills
    "leadership", "communication", "teamwork", "problem solving", "analytical",
    "project management", "mentoring", "collaboration", "presentation",
    "critical thinking", "time management", "adaptability", "creativity",
    
    # Business & Management
    "product management", "stakeholder management", "requirements analysis",
    "business analysis", "risk management", "budget management", "vendor management",
    
    # Security
    "cybersecurity", "penetration testing", "owasp", "encryption", "oauth",
    "jwt", "ssl/tls", "firewall", "vulnerability assessment", "soc", "siem",
    
    # Other Technical
    "api development", "web services", "json", "xml", "yaml", "regex",
    "shell scripting", "linux", "unix", "windows server", "networking",
    "tcp/ip", "dns", "load balancing", "cdn", "nginx", "apache",
    
    # Emerging Technologies
    "blockchain", "web3", "smart contracts", "solidity", "ethereum",
    "ar/vr", "iot", "edge computing", "quantum computing",
    
    # Data & Analytics
    "data analysis", "data visualization", "tableau", "power bi", "looker",
    "excel", "google analytics", "a/b testing", "statistics", "etl",
    
    # Industry-Specific
    "fintech", "healthcare", "e-commerce", "edtech", "saas", "erp", "crm",
}

# Action verbs for resume quality scoring
ACTION_VERBS = {
    "achieved", "accomplished", "improved", "increased", "decreased", "reduced",
    "developed", "created", "designed", "built", "implemented", "launched",
    "led", "managed", "coordinated", "directed", "supervised", "mentored",
    "analyzed", "evaluated", "assessed", "researched", "investigated",
    "optimized", "streamlined", "enhanced", "upgraded", "modernized",
    "collaborated", "partnered", "facilitated", "coordinated", "contributed",
    "delivered", "completed", "executed", "performed", "conducted",
    "initiated", "established", "founded", "pioneered", "spearheaded",
    "resolved", "solved", "troubleshot", "debugged", "fixed",
    "automated", "integrated", "deployed", "migrated", "refactored",
}

# Buzzwords to avoid (overused, vague terms)
BUZZWORDS_TO_AVOID = {
    "synergy", "leverage", "paradigm", "disruptive", "innovative",
    "guru", "ninja", "rockstar", "wizard", "expert level",
    "best of breed", "cutting edge", "world-class", "game-changing",
    "hard worker", "team player", "go-getter", "self-starter",
}

# Education keywords
EDUCATION_KEYWORDS = {
    "bachelor", "master", "phd", "doctorate", "mba", "associate",
    "b.s.", "m.s.", "b.a.", "m.a.", "b.tech", "m.tech", "b.e.", "m.e.",
    "computer science", "engineering", "information technology",
    "software engineering", "data science", "business administration",
}

# ATS-friendly section headings
ATS_SECTION_HEADINGS = {
    "summary": ["summary", "professional summary", "profile", "objective"],
    "experience": ["experience", "work experience", "professional experience", "employment history"],
    "education": ["education", "academic background", "qualifications"],
    "skills": ["skills", "technical skills", "core competencies", "expertise"],
    "projects": ["projects", "key projects", "notable projects"],
    "certifications": ["certifications", "certificates", "licenses"],
    "awards": ["awards", "honors", "achievements"],
}
