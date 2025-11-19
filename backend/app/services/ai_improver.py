from typing import Dict, Any, List
import google.generativeai as genai
from app.config import settings


class AIImprover:
    """
    Use Gemini API to provide AI-powered resume improvement suggestions
    """
    
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
    
    def improve_bullet_point(
        self,
        bullet_point: str,
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """
        Improve a single bullet point with stronger action verbs and metrics
        """
        if not self.model:
            return self._fallback_improvement(bullet_point)
        
        prompt = f"""
You are an expert resume writer. Improve this resume bullet point by:
1. Starting with a strong action verb
2. Adding quantifiable metrics if possible
3. Making it more impactful and concise
4. Using a {tone} tone

Original bullet point:
{bullet_point}

Provide the improved version and briefly explain the changes made.
Format your response as:
IMPROVED: <improved bullet point>
CHANGES: <list of changes made>
"""
        
        try:
            response = self.model.generate_content(prompt)
            result = response.text
            
            # Parse response
            improved = ""
            changes = []
            
            for line in result.split('\n'):
                if line.startswith('IMPROVED:'):
                    improved = line.replace('IMPROVED:', '').strip()
                elif line.startswith('CHANGES:'):
                    changes_text = line.replace('CHANGES:', '').strip()
                    changes = [c.strip() for c in changes_text.split(',')]
            
            if not improved:
                improved = result.split('\n')[0]  # Fallback to first line
            
            return {
                "original": bullet_point,
                "improved": improved,
                "changes": changes if changes else ["Improved with AI suggestions"]
            }
        
        except Exception as e:
            return self._fallback_improvement(bullet_point)
    
    def improve_section(
        self,
        section: str,
        content: str,
        tone: str = "professional"
    ) -> Dict[str, Any]:
        """
        Improve an entire resume section
        """
        if not self.model:
            return self._fallback_section_improvement(section, content)
        
        prompts = {
            "summary": f"""
You are an expert resume writer. Improve this professional summary to be more compelling and concise.
Use a {tone} tone. Make it achievement-focused and include key strengths.

Original summary:
{content}

Provide the improved version and list the key improvements made.
Format as:
IMPROVED: <improved summary>
KEY_IMPROVEMENTS: <comma-separated list>
""",
            "experience": f"""
You are an expert resume writer. Improve this experience section by:
1. Using stronger action verbs
2. Adding quantifiable achievements
3. Making accomplishments more specific
4. Using a {tone} tone

Original experience:
{content}

Provide the improved version and list the key changes.
Format as:
IMPROVED: <improved experience>
KEY_CHANGES: <comma-separated list>
""",
            "skills": f"""
You are an expert resume writer. Optimize this skills section by:
1. Organizing skills into clear categories
2. Prioritizing the most relevant skills
3. Using industry-standard terminology

Original skills:
{content}

Provide the improved version.
Format as:
IMPROVED: <improved skills>
ORGANIZATION: <how skills were organized>
"""
        }
        
        prompt = prompts.get(
            section,
            f"""
You are an expert resume writer. Improve this {section} section to be more professional and impactful.
Use a {tone} tone.

Original content:
{content}

Provide an improved version and list the changes made.
Format as:
IMPROVED: <improved content>
CHANGES: <comma-separated list>
"""
        )
        
        try:
            response = self.model.generate_content(prompt)
            result = response.text
            
            # Parse response
            improved = ""
            changes = []
            
            lines = result.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('IMPROVED:'):
                    # Get all content after IMPROVED: until next section
                    improved_lines = [line.replace('IMPROVED:', '').strip()]
                    for j in range(i + 1, len(lines)):
                        if lines[j].startswith(('KEY_IMPROVEMENTS:', 'KEY_CHANGES:', 'CHANGES:', 'ORGANIZATION:')):
                            break
                        improved_lines.append(lines[j])
                    improved = '\n'.join(improved_lines).strip()
                
                elif any(line.startswith(prefix) for prefix in ['KEY_IMPROVEMENTS:', 'KEY_CHANGES:', 'CHANGES:']):
                    for prefix in ['KEY_IMPROVEMENTS:', 'KEY_CHANGES:', 'CHANGES:']:
                        if line.startswith(prefix):
                            changes_text = line.replace(prefix, '').strip()
                            changes = [c.strip() for c in changes_text.split(',')]
                            break
            
            if not improved:
                improved = '\n'.join(lines[:10])  # Fallback
            
            return {
                "original": content,
                "improved": improved,
                "changes": changes if changes else ["Improved with AI suggestions"],
                "section": section
            }
        
        except Exception as e:
            return self._fallback_section_improvement(section, content)
    
    def generate_missing_summary(
        self,
        resume_text: str,
        skills: List[str],
        experience_years: float = None
    ) -> str:
        """
        Generate a professional summary if missing
        """
        if not self.model:
            return self._fallback_summary(skills, experience_years)
        
        exp_text = f"{experience_years} years of" if experience_years else ""
        skills_text = ", ".join(skills[:10]) if skills else "relevant technical"
        
        prompt = f"""
Create a compelling professional summary for a resume based on:
- {exp_text} experience
- Key skills: {skills_text}

The summary should be:
- 3-4 sentences
- Achievement-focused
- Professional tone
- Highlight key strengths and value proposition

Format: Just provide the summary text, nothing else.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception:
            return self._fallback_summary(skills, experience_years)
    
    def suggest_metrics_to_add(
        self,
        content: str
    ) -> List[str]:
        """
        Suggest quantifiable metrics that could be added to accomplishments
        """
        if not self.model:
            return self._fallback_metrics()
        
        prompt = f"""
Analyze this resume content and suggest specific quantifiable metrics that could be added to make accomplishments more impactful.

Content:
{content[:1000]}

Provide 5 specific suggestions for metrics to add (e.g., "Add percentage of improvement achieved", "Include number of team members managed").
Format as a numbered list.
"""
        
        try:
            response = self.model.generate_content(prompt)
            result = response.text
            
            # Parse numbered list
            suggestions = []
            for line in result.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Remove numbering
                    clean_line = line.lstrip('0123456789.-•) ').strip()
                    if clean_line:
                        suggestions.append(clean_line)
            
            return suggestions[:5]
        
        except Exception:
            return self._fallback_metrics()
    
    def _fallback_improvement(self, bullet_point: str) -> Dict[str, Any]:
        """Fallback when Gemini API is not available"""
        # Simple rule-based improvement
        improved = bullet_point
        changes = []
        
        # Add action verb if not present
        action_verbs = ["Developed", "Implemented", "Achieved", "Improved", "Led"]
        if not any(improved.startswith(verb) for verb in action_verbs):
            improved = f"Developed {improved.lower()}"
            changes.append("Added strong action verb")
        
        return {
            "original": bullet_point,
            "improved": improved,
            "changes": changes if changes else ["Basic formatting improvements"]
        }
    
    def _fallback_section_improvement(self, section: str, content: str) -> Dict[str, Any]:
        """Fallback section improvement"""
        return {
            "original": content,
            "improved": content,
            "changes": ["AI service unavailable - showing original content"],
            "section": section
        }
    
    def _fallback_summary(self, skills: List[str], experience_years: float = None) -> str:
        """Fallback summary generation"""
        exp_text = f"{int(experience_years)}+ years" if experience_years else "experienced"
        skills_text = ", ".join(skills[:5]) if skills else "technical"
        
        return f"Results-driven professional with {exp_text} of experience in {skills_text}. Proven track record of delivering high-quality solutions and driving business value through technical expertise and collaboration."
    
    def _fallback_metrics(self) -> List[str]:
        """Fallback metrics suggestions"""
        return [
            "Add percentage of improvement or increase achieved",
            "Include specific dollar amounts or budget sizes",
            "Mention number of users, customers, or stakeholders impacted",
            "Specify team size if you managed or led people",
            "Quantify time saved or efficiency gains"
        ]
