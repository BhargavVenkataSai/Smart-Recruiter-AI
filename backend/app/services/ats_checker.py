from typing import Dict, Any, List
import re


class ATSChecker:
    """
    Check resume for ATS (Applicant Tracking System) compatibility
    Identify formatting issues and provide recommendations
    """
    
    def __init__(self):
        self.issues = []
    
    def check_formatting_complexity(self, text: str) -> List[Dict[str, Any]]:
        """
        Check for complex formatting that ATS systems might struggle with
        """
        issues = []
        
        # Check for tables (multiple consecutive tabs or pipes)
        if re.search(r'\t{2,}|\|{2,}', text):
            issues.append({
                "type": "formatting",
                "severity": "high",
                "issue": "Complex tables detected",
                "description": "Tables may not parse correctly in ATS systems",
                "recommendation": "Use simple bullet points instead of tables"
            })
        
        # Check for multiple columns (many spaces in a row)
        if re.search(r' {10,}', text):
            issues.append({
                "type": "formatting",
                "severity": "high",
                "issue": "Multi-column layout detected",
                "description": "Multiple columns can confuse ATS parsers",
                "recommendation": "Use a single-column layout"
            })
        
        # Check for special characters
        special_chars = ['§', '†', '‡', '¶', '•', '◦', '▪', '▫']
        found_special = [char for char in special_chars if char in text]
        if found_special:
            issues.append({
                "type": "formatting",
                "severity": "medium",
                "issue": "Special characters found",
                "description": f"Characters like {', '.join(found_special[:3])} may not render correctly",
                "recommendation": "Use standard bullets (-, *) or remove special characters"
            })
        
        # Check for text boxes/graphics indicators
        if re.search(r'\[.*box.*\]|\[.*image.*\]|\[.*graphic.*\]', text, re.IGNORECASE):
            issues.append({
                "type": "formatting",
                "severity": "high",
                "issue": "Text boxes or images detected",
                "description": "ATS systems cannot read text in images or text boxes",
                "recommendation": "Convert all content to plain text format"
            })
        
        return issues
    
    def check_section_headings(self, sections: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Check if resume uses standard, ATS-friendly section headings
        """
        issues = []
        
        standard_headings = {
            "summary": ["summary", "professional summary", "profile", "objective"],
            "experience": ["experience", "work experience", "professional experience", "employment"],
            "education": ["education", "academic background"],
            "skills": ["skills", "technical skills", "core competencies"]
        }
        
        # Check for required sections
        required = ["experience", "education", "skills"]
        for req in required:
            found = False
            for section_name in sections.keys():
                if any(std in section_name.lower() for std in standard_headings.get(req, [])):
                    found = True
                    break
            
            if not found:
                issues.append({
                    "type": "structure",
                    "severity": "high",
                    "issue": f"Missing standard '{req}' section",
                    "description": f"ATS systems look for standard section headings like '{req.title()}'",
                    "recommendation": f"Add a section with heading '{req.title()}'"
                })
        
        # Check for non-standard headings
        non_standard_patterns = [
            "what i do", "my story", "about me", "why hire me",
            "my expertise", "what i bring"
        ]
        
        for section_name in sections.keys():
            if any(pattern in section_name.lower() for pattern in non_standard_patterns):
                issues.append({
                    "type": "structure",
                    "severity": "medium",
                    "issue": f"Non-standard section heading: '{section_name}'",
                    "description": "Creative headings may not be recognized by ATS",
                    "recommendation": "Use standard headings like 'Summary', 'Experience', 'Skills'"
                })
        
        return issues
    
    def check_contact_information(self, contact_info: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Verify contact information is present and properly formatted
        """
        issues = []
        
        if not contact_info.get("email"):
            issues.append({
                "type": "contact",
                "severity": "critical",
                "issue": "Email address not found",
                "description": "ATS systems need to extract your email address",
                "recommendation": "Add a clearly visible email address at the top of your resume"
            })
        
        if not contact_info.get("phone"):
            issues.append({
                "type": "contact",
                "severity": "high",
                "issue": "Phone number not found",
                "description": "Missing contact phone number",
                "recommendation": "Add your phone number in a standard format (e.g., 123-456-7890)"
            })
        
        return issues
    
    def check_file_compatibility(self, filename: str) -> List[Dict[str, Any]]:
        """
        Check if file type is ATS-friendly
        """
        issues = []
        
        if filename.lower().endswith('.pdf'):
            # PDF is generally good, but warn about potential issues
            pass
        elif filename.lower().endswith('.docx'):
            # DOCX is excellent for ATS
            pass
        else:
            issues.append({
                "type": "file_type",
                "severity": "critical",
                "issue": "Unsupported file format",
                "description": f"File format may not be ATS-compatible",
                "recommendation": "Use .docx or .pdf format"
            })
        
        return issues
    
    def check_keywords(self, text: str, skills: List[str]) -> List[Dict[str, Any]]:
        """
        Check keyword density and relevance
        """
        issues = []
        
        word_count = len(text.split())
        skill_count = len(skills)
        
        if word_count > 0:
            keyword_density = (skill_count / word_count) * 100
            
            if keyword_density < 2:
                issues.append({
                    "type": "keywords",
                    "severity": "high",
                    "issue": "Low keyword density",
                    "description": f"Only {skill_count} technical skills found in {word_count} words",
                    "recommendation": "Include more relevant technical skills and industry keywords"
                })
        
        # Check for common keywords that should be present
        important_keywords = [
            "experience", "developed", "managed", "led", "implemented",
            "improved", "achieved", "created"
        ]
        
        text_lower = text.lower()
        missing_keywords = [kw for kw in important_keywords if kw not in text_lower]
        
        if len(missing_keywords) > 5:
            issues.append({
                "type": "keywords",
                "severity": "medium",
                "issue": "Missing common action words",
                "description": "Resume lacks strong action verbs",
                "recommendation": "Use action verbs like 'developed', 'led', 'achieved', 'improved'"
            })
        
        return issues
    
    def check_length(self, text: str) -> List[Dict[str, Any]]:
        """
        Check if resume length is appropriate
        """
        issues = []
        
        word_count = len(text.split())
        
        if word_count < 300:
            issues.append({
                "type": "length",
                "severity": "medium",
                "issue": "Resume too short",
                "description": f"Only {word_count} words - may appear incomplete",
                "recommendation": "Expand to 400-800 words with detailed accomplishments"
            })
        elif word_count > 1200:
            issues.append({
                "type": "length",
                "severity": "low",
                "issue": "Resume too long",
                "description": f"{word_count} words - may be too detailed",
                "recommendation": "Condense to 400-800 words, focus on most relevant experience"
            })
        
        return issues
    
    def check_dates_format(self, text: str) -> List[Dict[str, Any]]:
        """
        Check if dates are consistently formatted
        """
        issues = []
        
        # Look for various date formats
        formats_found = []
        
        if re.search(r'\d{4}\s*[-–]\s*\d{4}', text):
            formats_found.append("YYYY-YYYY")
        
        if re.search(r'[A-Z][a-z]{2,}\s+\d{4}', text):
            formats_found.append("Month YYYY")
        
        if re.search(r'\d{1,2}/\d{4}', text):
            formats_found.append("MM/YYYY")
        
        # If multiple different formats, flag as inconsistent
        if len(formats_found) > 2:
            issues.append({
                "type": "formatting",
                "severity": "low",
                "issue": "Inconsistent date formatting",
                "description": "Multiple date formats detected",
                "recommendation": "Use consistent date format throughout (e.g., 'Month YYYY - Month YYYY')"
            })
        
        return issues
    
    def calculate_ats_score(self, all_issues: List[Dict[str, Any]]) -> float:
        """
        Calculate overall ATS compatibility score
        """
        # Start with perfect score
        score = 100.0
        
        # Deduct points based on severity
        severity_penalties = {
            "critical": 20,
            "high": 10,
            "medium": 5,
            "low": 2
        }
        
        for issue in all_issues:
            severity = issue.get("severity", "low")
            penalty = severity_penalties.get(severity, 2)
            score -= penalty
        
        # Ensure score is between 0 and 100
        return max(0.0, min(100.0, score))
    
    def check_ats_compatibility(
        self,
        text: str,
        sections: Dict[str, str],
        contact_info: Dict[str, str],
        skills: List[str],
        filename: str
    ) -> Dict[str, Any]:
        """
        Main method to perform comprehensive ATS compatibility check
        """
        all_issues = []
        
        # Run all checks
        all_issues.extend(self.check_formatting_complexity(text))
        all_issues.extend(self.check_section_headings(sections))
        all_issues.extend(self.check_contact_information(contact_info))
        all_issues.extend(self.check_file_compatibility(filename))
        all_issues.extend(self.check_keywords(text, skills))
        all_issues.extend(self.check_length(text))
        all_issues.extend(self.check_dates_format(text))
        
        # Calculate score
        ats_score = self.calculate_ats_score(all_issues)
        
        # Count issues by severity
        severity_breakdown = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for issue in all_issues:
            severity = issue.get("severity", "low")
            severity_breakdown[severity] += 1
        
        # Generate overall recommendations
        recommendations = self._generate_recommendations(all_issues, ats_score)
        
        return {
            "ats_score": round(ats_score, 1),
            "issues": all_issues,
            "severity_breakdown": severity_breakdown,
            "recommendations": recommendations,
            "total_issues": len(all_issues),
            "status": self._get_status(ats_score)
        }
    
    def _get_status(self, score: float) -> str:
        """Get status based on ATS score"""
        if score >= 90:
            return "Excellent"
        elif score >= 75:
            return "Good"
        elif score >= 60:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def _generate_recommendations(
        self,
        issues: List[Dict[str, Any]],
        score: float
    ) -> List[str]:
        """Generate prioritized recommendations"""
        recommendations = []
        
        # Group issues by type
        critical_issues = [i for i in issues if i.get("severity") == "critical"]
        high_issues = [i for i in issues if i.get("severity") == "high"]
        
        # Add critical issue recommendations first
        for issue in critical_issues:
            recommendations.append(f"🔴 {issue['recommendation']}")
        
        # Add high priority recommendations
        for issue in high_issues[:3]:  # Limit to top 3
            recommendations.append(f"⚠️ {issue['recommendation']}")
        
        # Add general recommendation based on score
        if score < 70:
            recommendations.append(
                "📋 Consider using a professional ATS-friendly resume template"
            )
        
        if score >= 90:
            recommendations.append(
                "✅ Your resume is highly ATS-compatible! Good job!"
            )
        
        return recommendations[:6]  # Limit to 6 recommendations
