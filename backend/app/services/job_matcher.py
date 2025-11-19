from typing import Dict, Any, List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from app.services.skill_extractor import SkillExtractor


class JobMatcher:
    """
    Match resumes with job descriptions using:
    1. Semantic similarity (sentence-transformers)
    2. Skill-based matching
    3. Weighted combined score
    """
    
    def __init__(self):
        # Load pre-trained sentence transformer model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.skill_extractor = SkillExtractor()
        
        # Weights for combined score
        self.semantic_weight = 0.6
        self.skill_weight = 0.4
    
    def calculate_semantic_similarity(
        self,
        resume_text: str,
        job_description: str
    ) -> float:
        """
        Calculate semantic similarity between resume and job description
        using sentence transformers
        """
        # Generate embeddings
        resume_embedding = self.model.encode([resume_text])
        job_embedding = self.model.encode([job_description])
        
        # Calculate cosine similarity
        similarity = cosine_similarity(resume_embedding, job_embedding)[0][0]
        
        # Convert to percentage (0-100)
        return float(similarity * 100)
    
    def calculate_skill_match(
        self,
        resume_skills: List[str],
        job_skills: List[str]
    ) -> Tuple[float, List[str], List[str]]:
        """
        Calculate skill-based matching score
        Returns: (score, matched_skills, missing_skills)
        """
        # Convert to sets for easier comparison
        resume_skills_set = set(skill.lower() for skill in resume_skills)
        job_skills_set = set(skill.lower() for skill in job_skills)
        
        # Find matches
        matched_skills_lower = resume_skills_set.intersection(job_skills_set)
        missing_skills_lower = job_skills_set - resume_skills_set
        
        # Get original casing for matched skills
        matched_skills = [
            skill for skill in job_skills 
            if skill.lower() in matched_skills_lower
        ]
        
        missing_skills = [
            skill for skill in job_skills 
            if skill.lower() in missing_skills_lower
        ]
        
        # Calculate match percentage
        if len(job_skills) > 0:
            score = (len(matched_skills) / len(job_skills)) * 100
        else:
            score = 0.0
        
        return float(score), matched_skills, missing_skills
    
    def categorize_missing_skills(
        self,
        missing_skills: List[str],
        job_description: str
    ) -> Dict[str, List[str]]:
        """
        Categorize missing skills as 'critical' or 'recommended'
        based on how they appear in job description
        """
        critical_keywords = [
            "required", "must have", "essential", "mandatory",
            "necessary", "critical", "important"
        ]
        
        job_lower = job_description.lower()
        critical_skills = []
        recommended_skills = []
        
        for skill in missing_skills:
            skill_lower = skill.lower()
            
            # Check if skill appears near critical keywords
            is_critical = False
            for keyword in critical_keywords:
                # Look for pattern: "required: python, java"
                pattern = f"{keyword}.*{skill_lower}"
                if pattern in job_lower:
                    is_critical = True
                    break
            
            if is_critical:
                critical_skills.append(skill)
            else:
                recommended_skills.append(skill)
        
        return {
            "critical": critical_skills,
            "recommended": recommended_skills
        }
    
    def generate_gap_analysis(
        self,
        resume_skills: List[str],
        job_skills: List[str],
        matched_skills: List[str],
        missing_skills: List[str],
        job_description: str
    ) -> Dict[str, Any]:
        """
        Generate detailed gap analysis between resume and job requirements
        """
        categorized_missing = self.categorize_missing_skills(
            missing_skills,
            job_description
        )
        
        # Calculate coverage
        total_required = len(job_skills)
        matched_count = len(matched_skills)
        missing_count = len(missing_skills)
        
        coverage_percentage = (matched_count / total_required * 100) if total_required > 0 else 0
        
        # Identify skill categories
        resume_skill_categories = self.skill_extractor.categorize_skills(resume_skills)
        job_skill_categories = self.skill_extractor.categorize_skills(job_skills)
        
        # Find category gaps
        category_gaps = {}
        for category, skills in job_skill_categories.items():
            resume_category_skills = set(s.lower() for s in resume_skill_categories.get(category, []))
            job_category_skills = set(s.lower() for s in skills)
            missing_in_category = job_category_skills - resume_category_skills
            
            if missing_in_category:
                category_gaps[category] = list(missing_in_category)
        
        return {
            "coverage_percentage": round(coverage_percentage, 1),
            "matched_count": matched_count,
            "missing_count": missing_count,
            "total_required": total_required,
            "critical_missing": categorized_missing["critical"],
            "recommended_missing": categorized_missing["recommended"],
            "category_gaps": category_gaps,
            "strength_areas": [
                category for category, skills in resume_skill_categories.items()
                if len(skills) >= 3
            ]
        }
    
    def generate_recommendations(
        self,
        match_score: float,
        gap_analysis: Dict[str, Any]
    ) -> List[str]:
        """
        Generate actionable recommendations based on match score and gaps
        """
        recommendations = []
        
        # Overall match assessment
        if match_score >= 80:
            recommendations.append(
                "🎯 Excellent match! Your profile aligns very well with this role."
            )
        elif match_score >= 60:
            recommendations.append(
                "✅ Good match. Consider highlighting relevant experience more prominently."
            )
        else:
            recommendations.append(
                "⚠️ Moderate match. Consider if this role aligns with your career goals."
            )
        
        # Critical skills recommendations
        critical_missing = gap_analysis.get("critical_missing", [])
        if critical_missing:
            recommendations.append(
                f"🔴 Critical skills to acquire: {', '.join(critical_missing[:3])}"
            )
        
        # Recommended skills
        recommended_missing = gap_analysis.get("recommended_missing", [])
        if recommended_missing:
            recommendations.append(
                f"📚 Recommended skills to learn: {', '.join(recommended_missing[:3])}"
            )
        
        # Category-specific recommendations
        category_gaps = gap_analysis.get("category_gaps", {})
        if "programming_languages" in category_gaps:
            recommendations.append(
                "💻 Consider learning the required programming languages"
            )
        
        if "frameworks" in category_gaps:
            recommendations.append(
                "🛠️ Familiarize yourself with the mentioned frameworks"
            )
        
        if "cloud_devops" in category_gaps:
            recommendations.append(
                "☁️ Gain experience with cloud/DevOps technologies"
            )
        
        # Coverage-based recommendations
        coverage = gap_analysis.get("coverage_percentage", 0)
        if coverage < 50:
            recommendations.append(
                "📈 Focus on developing skills in the areas where you have the largest gaps"
            )
        elif coverage >= 75:
            recommendations.append(
                "⭐ Your skill set is strong! Emphasize your matching skills in your application."
            )
        
        return recommendations[:6]  # Limit to 6 recommendations
    
    def match_resume_to_job(
        self,
        resume_text: str,
        resume_skills: List[str],
        job_description: str
    ) -> Dict[str, Any]:
        """
        Main method to match resume to job description
        Returns comprehensive matching analysis
        """
        # Extract skills from job description
        job_skills = self.skill_extractor.extract_skills_from_job_description(
            job_description
        )
        
        # Calculate semantic similarity
        semantic_score = self.calculate_semantic_similarity(
            resume_text,
            job_description
        )
        
        # Calculate skill match
        skill_score, matched_skills, missing_skills = self.calculate_skill_match(
            resume_skills,
            job_skills
        )
        
        # Calculate weighted combined score
        combined_score = (
            semantic_score * self.semantic_weight +
            skill_score * self.skill_weight
        )
        
        # Generate gap analysis
        gap_analysis = self.generate_gap_analysis(
            resume_skills,
            job_skills,
            matched_skills,
            missing_skills,
            job_description
        )
        
        # Generate recommendations
        recommendations = self.generate_recommendations(
            combined_score,
            gap_analysis
        )
        
        return {
            "match_score": round(combined_score, 1),
            "semantic_score": round(semantic_score, 1),
            "skill_score": round(skill_score, 1),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "gap_analysis": gap_analysis,
            "recommendations": recommendations,
            "job_skills_count": len(job_skills),
            "resume_skills_count": len(resume_skills)
        }
    
    def batch_match_jobs(
        self,
        resume_text: str,
        resume_skills: List[str],
        jobs: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Match resume against multiple jobs and rank them
        jobs: List of {title, company, description}
        """
        results = []
        
        for job in jobs:
            match_result = self.match_resume_to_job(
                resume_text,
                resume_skills,
                job["description"]
            )
            
            results.append({
                "job_title": job.get("title", "Unknown"),
                "company": job.get("company", "Unknown"),
                "match_score": match_result["match_score"],
                "semantic_score": match_result["semantic_score"],
                "skill_score": match_result["skill_score"],
                "matched_skills": match_result["matched_skills"],
                "missing_skills": match_result["missing_skills"],
                "gap_analysis": match_result["gap_analysis"]
            })
        
        # Sort by match score (descending)
        results.sort(key=lambda x: x["match_score"], reverse=True)
        
        # Add rank
        for idx, result in enumerate(results, 1):
            result["rank"] = idx
        
        return results
