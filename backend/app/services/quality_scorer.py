import re
from typing import Dict, Any, List
from app.utils.skills_database import ACTION_VERBS, BUZZWORDS_TO_AVOID, ATS_SECTION_HEADINGS


class QualityScorer:
    """
    Calculate resume quality score based on multiple factors:
    - Completeness (30%): All required sections present
    - Formatting (20%): Proper structure, bullet points
    - Content Quality (30%): Action verbs, metrics, no buzzwords
    - Keyword Optimization (20%): ATS-friendly keywords
    """
    
    def __init__(self):
        self.action_verbs = ACTION_VERBS
        self.buzzwords = BUZZWORDS_TO_AVOID
        self.required_sections = ["summary", "experience", "education", "skills"]
    
    def calculate_completeness_score(self, sections: Dict[str, str]) -> tuple:
        """
        Calculate completeness score based on presence of required sections
        Returns (score, details)
        """
        score = 0
        max_score = 100
        section_scores = {}
        
        # Required sections (70 points)
        required_present = 0
        for section in self.required_sections:
            if section in sections and sections[section]:
                required_present += 1
                section_scores[section] = "present"
            else:
                section_scores[section] = "missing"
        
        score += (required_present / len(self.required_sections)) * 70
        
        # Optional sections (30 points bonus)
        optional_sections = ["projects", "certifications", "awards"]
        optional_present = 0
        for section in optional_sections:
            if section in sections and sections[section]:
                optional_present += 1
                section_scores[section] = "present"
        
        score += (optional_present / len(optional_sections)) * 30
        
        details = {
            "required_sections": section_scores,
            "required_present": required_present,
            "required_total": len(self.required_sections),
            "optional_present": optional_present
        }
        
        return min(score, max_score), details
    
    def calculate_formatting_score(self, text: str, sections: Dict[str, str]) -> tuple:
        """
        Calculate formatting score based on structure and readability
        """
        score = 0
        max_score = 100
        details = {}
        
        # Check for bullet points (40 points)
        bullet_patterns = [r'^\s*[•\-\*\◦]', r'^\s*\d+\.']
        bullet_count = 0
        for pattern in bullet_patterns:
            bullet_count += len(re.findall(pattern, text, re.MULTILINE))
        
        if bullet_count >= 10:
            score += 40
            details["bullet_points"] = "excellent"
        elif bullet_count >= 5:
            score += 25
            details["bullet_points"] = "good"
        else:
            score += 10
            details["bullet_points"] = "needs_improvement"
        
        # Check length (20 points)
        word_count = len(text.split())
        if 400 <= word_count <= 800:
            score += 20
            details["length"] = "optimal"
        elif 300 <= word_count < 400 or 800 < word_count <= 1000:
            score += 15
            details["length"] = "acceptable"
        else:
            score += 5
            details["length"] = "too_short" if word_count < 300 else "too_long"
        
        details["word_count"] = word_count
        
        # Check section organization (20 points)
        if len(sections) >= 4:
            score += 20
            details["organization"] = "well_organized"
        elif len(sections) >= 3:
            score += 15
            details["organization"] = "adequately_organized"
        else:
            score += 5
            details["organization"] = "poorly_organized"
        
        # Check for proper capitalization (10 points)
        lines = text.split('\n')
        properly_capitalized = sum(1 for line in lines if line and line[0].isupper())
        capitalization_ratio = properly_capitalized / max(len(lines), 1)
        
        if capitalization_ratio >= 0.7:
            score += 10
            details["capitalization"] = "good"
        else:
            score += 5
            details["capitalization"] = "needs_improvement"
        
        # Check for consistent formatting (10 points)
        # Simple heuristic: check if dates are consistently formatted
        date_patterns = [
            r'\d{4}\s*[-–—]\s*\d{4}',
            r'\d{4}\s*[-–—]\s*(?:present|current)',
            r'[A-Z][a-z]+\s+\d{4}'
        ]
        
        date_matches = sum(len(re.findall(pattern, text)) for pattern in date_patterns)
        if date_matches >= 2:
            score += 10
            details["date_formatting"] = "consistent"
        else:
            score += 5
            details["date_formatting"] = "inconsistent"
        
        return min(score, max_score), details
    
    def calculate_content_score(self, text: str) -> tuple:
        """
        Calculate content quality score based on action verbs and metrics
        """
        score = 0
        max_score = 100
        details = {}
        text_lower = text.lower()
        
        # Count action verbs (40 points)
        action_verb_count = 0
        found_action_verbs = []
        for verb in self.action_verbs:
            pattern = r'\b' + re.escape(verb) + r'\b'
            if re.search(pattern, text_lower):
                action_verb_count += 1
                found_action_verbs.append(verb)
        
        if action_verb_count >= 15:
            score += 40
            details["action_verbs"] = "excellent"
        elif action_verb_count >= 10:
            score += 30
            details["action_verbs"] = "good"
        elif action_verb_count >= 5:
            score += 20
            details["action_verbs"] = "fair"
        else:
            score += 10
            details["action_verbs"] = "needs_improvement"
        
        details["action_verb_count"] = action_verb_count
        details["found_action_verbs"] = found_action_verbs[:10]  # Sample
        
        # Count quantifiable metrics (30 points)
        metric_patterns = [
            r'\d+%',  # Percentages
            r'\$\d+[KkMmBb]?',  # Dollar amounts
            r'\d+[KkMmBb]\+?',  # Numbers with K, M, B
            r'\d+x',  # Multipliers
        ]
        
        metric_count = 0
        for pattern in metric_patterns:
            metric_count += len(re.findall(pattern, text))
        
        if metric_count >= 8:
            score += 30
            details["metrics"] = "excellent"
        elif metric_count >= 5:
            score += 20
            details["metrics"] = "good"
        elif metric_count >= 2:
            score += 10
            details["metrics"] = "fair"
        else:
            details["metrics"] = "missing"
        
        details["metric_count"] = metric_count
        
        # Check for buzzwords (penalty up to -10, bonus up to 15)
        buzzword_count = 0
        for buzzword in self.buzzwords:
            pattern = r'\b' + re.escape(buzzword) + r'\b'
            if re.search(pattern, text_lower):
                buzzword_count += 1
        
        if buzzword_count == 0:
            score += 15
            details["buzzwords"] = "none"
        elif buzzword_count <= 2:
            score += 10
            details["buzzwords"] = "minimal"
        else:
            score += 5
            details["buzzwords"] = "too_many"
        
        details["buzzword_count"] = buzzword_count
        
        # Check for specific accomplishments (15 points)
        accomplishment_keywords = [
            "achieved", "improved", "increased", "reduced", "launched",
            "delivered", "implemented", "created", "built"
        ]
        
        accomplishment_count = 0
        for keyword in accomplishment_keywords:
            accomplishment_count += len(re.findall(r'\b' + keyword + r'\b', text_lower))
        
        if accomplishment_count >= 5:
            score += 15
            details["accomplishments"] = "well_documented"
        elif accomplishment_count >= 3:
            score += 10
            details["accomplishments"] = "adequately_documented"
        else:
            score += 5
            details["accomplishments"] = "needs_more_detail"
        
        return min(score, max_score), details
    
    def calculate_keyword_score(self, text: str, skills: List[str]) -> tuple:
        """
        Calculate keyword optimization score for ATS
        """
        score = 0
        max_score = 100
        details = {}
        
        # Skills density (50 points)
        word_count = len(text.split())
        skill_count = len(skills)
        
        if word_count > 0:
            skill_density = (skill_count / word_count) * 100
            
            if skill_density >= 5:
                score += 50
                details["skill_density"] = "optimal"
            elif skill_density >= 3:
                score += 35
                details["skill_density"] = "good"
            elif skill_density >= 1:
                score += 20
                details["skill_density"] = "fair"
            else:
                score += 10
                details["skill_density"] = "low"
            
            details["skill_density_percentage"] = round(skill_density, 2)
        
        details["skill_count"] = skill_count
        
        # Check for industry keywords (30 points)
        industry_keywords = [
            "leadership", "management", "development", "analysis",
            "project", "team", "communication", "technical"
        ]
        
        keyword_count = 0
        for keyword in industry_keywords:
            if keyword in text.lower():
                keyword_count += 1
        
        score += (keyword_count / len(industry_keywords)) * 30
        details["industry_keywords_present"] = keyword_count
        
        # Check for ATS-friendly section headings (20 points)
        heading_score = 0
        for section_type, headings in ATS_SECTION_HEADINGS.items():
            for heading in headings:
                if heading in text.lower():
                    heading_score += 1
                    break
        
        score += (heading_score / len(ATS_SECTION_HEADINGS)) * 20
        details["ats_headings_present"] = heading_score
        
        return min(score, max_score), details
    
    def calculate_overall_score(
        self,
        text: str,
        sections: Dict[str, str],
        skills: List[str]
    ) -> Dict[str, Any]:
        """
        Calculate overall resume quality score with weighted components
        """
        # Calculate individual scores
        completeness_score, completeness_details = self.calculate_completeness_score(sections)
        formatting_score, formatting_details = self.calculate_formatting_score(text, sections)
        content_score, content_details = self.calculate_content_score(text)
        keyword_score, keyword_details = self.calculate_keyword_score(text, skills)
        
        # Weighted average
        weights = {
            "completeness": 0.30,
            "formatting": 0.20,
            "content": 0.30,
            "keyword": 0.20
        }
        
        overall_score = (
            completeness_score * weights["completeness"] +
            formatting_score * weights["formatting"] +
            content_score * weights["content"] +
            keyword_score * weights["keyword"]
        )
        
        return {
            "overall_score": round(overall_score, 1),
            "completeness_score": round(completeness_score, 1),
            "formatting_score": round(formatting_score, 1),
            "content_score": round(content_score, 1),
            "keyword_score": round(keyword_score, 1),
            "details": {
                "completeness": completeness_details,
                "formatting": formatting_details,
                "content": content_details,
                "keyword": keyword_details
            },
            "grade": self._get_grade(overall_score),
            "recommendations": self._generate_recommendations(
                overall_score,
                completeness_details,
                formatting_details,
                content_details,
                keyword_details
            )
        }
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(
        self,
        overall_score: float,
        completeness: dict,
        formatting: dict,
        content: dict,
        keyword: dict
    ) -> List[str]:
        """Generate actionable recommendations for improvement"""
        recommendations = []
        
        # Completeness recommendations
        missing_required = [k for k, v in completeness.get("required_sections", {}).items() if v == "missing"]
        if missing_required:
            recommendations.append(f"Add missing required sections: {', '.join(missing_required)}")
        
        # Formatting recommendations
        if formatting.get("bullet_points") == "needs_improvement":
            recommendations.append("Use more bullet points to improve readability (aim for 10+ bullet points)")
        
        if formatting.get("length") == "too_short":
            recommendations.append("Expand your resume to 400-800 words for optimal length")
        elif formatting.get("length") == "too_long":
            recommendations.append("Condense your resume to 400-800 words for better impact")
        
        # Content recommendations
        if content.get("action_verbs") in ["needs_improvement", "fair"]:
            recommendations.append("Start more bullet points with strong action verbs (e.g., 'Achieved', 'Developed', 'Led')")
        
        if content.get("metrics") in ["missing", "fair"]:
            recommendations.append("Add quantifiable metrics (e.g., '30% increase', '$2M revenue', '500+ users')")
        
        if content.get("buzzword_count", 0) > 3:
            recommendations.append("Remove vague buzzwords and replace with specific accomplishments")
        
        # Keyword recommendations
        if keyword.get("skill_density") == "low":
            recommendations.append("Include more relevant technical skills and keywords")
        
        if keyword.get("ats_headings_present", 0) < 4:
            recommendations.append("Use standard section headings (e.g., 'Experience', 'Education', 'Skills') for better ATS compatibility")
        
        # General recommendations
        if overall_score < 70:
            recommendations.append("Consider having your resume professionally reviewed")
        
        return recommendations[:5]  # Limit to top 5 recommendations
