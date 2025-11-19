import re
from typing import List, Set
import spacy
from app.utils.skills_database import TECH_SKILLS, EDUCATION_KEYWORDS


class SkillExtractor:
    """
    Extract skills from resume text using NLP and predefined skill database
    """
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # If model not found, provide helpful error
            raise RuntimeError(
                "spaCy model 'en_core_web_sm' not found. "
                "Please install it using: python -m spacy download en_core_web_sm"
            )
        
        self.tech_skills = TECH_SKILLS
        self.education_keywords = EDUCATION_KEYWORDS
    
    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract technical skills from text using multiple methods
        """
        text_lower = text.lower()
        found_skills = set()
        
        # Method 1: Direct matching with skill database
        for skill in self.tech_skills:
            # Use word boundaries for more accurate matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)
        
        # Method 2: Use spaCy NER to find potential skills
        doc = self.nlp(text)
        
        # Extract noun chunks as potential skills
        for chunk in doc.noun_chunks:
            chunk_text = chunk.text.lower().strip()
            if chunk_text in self.tech_skills:
                found_skills.add(chunk_text)
        
        # Extract entities
        for ent in doc.ents:
            if ent.label_ in ["PRODUCT", "ORG", "GPE"]:
                ent_text = ent.text.lower().strip()
                if ent_text in self.tech_skills:
                    found_skills.add(ent_text)
        
        return sorted(list(found_skills))
    
    def extract_education(self, text: str) -> List[str]:
        """
        Extract education degrees and institutions
        """
        education_list = []
        text_lower = text.lower()
        
        # Find degree keywords
        for keyword in self.education_keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                # Try to extract the full degree line
                lines = text.split('\n')
                for line in lines:
                    if keyword in line.lower() and len(line) < 200:
                        education_list.append(line.strip())
                        break
        
        # Remove duplicates while preserving order
        seen = set()
        unique_education = []
        for edu in education_list:
            if edu.lower() not in seen:
                seen.add(edu.lower())
                unique_education.append(edu)
        
        return unique_education[:5]  # Limit to 5 entries
    
    def extract_skills_from_job_description(self, job_description: str) -> List[str]:
        """
        Extract required skills from job description
        """
        return self.extract_skills_from_text(job_description)
    
    def categorize_skills(self, skills: List[str]) -> dict:
        """
        Categorize skills into different categories
        """
        categories = {
            "programming_languages": [],
            "frameworks": [],
            "databases": [],
            "cloud_devops": [],
            "tools": [],
            "soft_skills": [],
            "other": []
        }
        
        programming = {"python", "java", "javascript", "typescript", "c++", "c#", "ruby", 
                      "php", "swift", "kotlin", "go", "rust", "scala", "r"}
        
        frameworks = {"react", "angular", "vue", "django", "flask", "fastapi", "spring", 
                     "asp.net", "laravel", "rails", "express", "next.js"}
        
        databases = {"sql", "postgresql", "mysql", "mongodb", "oracle", "redis", 
                    "cassandra", "elasticsearch", "dynamodb", "firebase"}
        
        cloud_devops = {"aws", "azure", "gcp", "docker", "kubernetes", "jenkins", 
                       "gitlab ci", "github actions", "terraform", "ansible"}
        
        tools = {"git", "jira", "confluence", "postman", "swagger", "figma", "vscode"}
        
        soft_skills = {"leadership", "communication", "teamwork", "problem solving", 
                      "analytical", "project management"}
        
        for skill in skills:
            skill_lower = skill.lower()
            if skill_lower in programming:
                categories["programming_languages"].append(skill)
            elif skill_lower in frameworks:
                categories["frameworks"].append(skill)
            elif skill_lower in databases:
                categories["databases"].append(skill)
            elif skill_lower in cloud_devops:
                categories["cloud_devops"].append(skill)
            elif skill_lower in tools:
                categories["tools"].append(skill)
            elif skill_lower in soft_skills:
                categories["soft_skills"].append(skill)
            else:
                categories["other"].append(skill)
        
        return {k: v for k, v in categories.items() if v}  # Remove empty categories
