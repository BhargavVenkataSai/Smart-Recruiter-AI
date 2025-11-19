import re
from typing import Dict, Any, List, Optional
import PyPDF2
import docx
from io import BytesIO


class ResumeParser:
    """
    Parse resumes from PDF and DOCX files
    Extract text and identify sections
    """
    
    def __init__(self):
        self.section_patterns = {
            "summary": r"(?i)(summary|objective|profile|about\s*me)",
            "experience": r"(?i)(experience|employment|work\s*history|professional\s*experience)",
            "education": r"(?i)(education|academic|qualifications)",
            "skills": r"(?i)(skills|technical\s*skills|competencies|expertise)",
            "projects": r"(?i)(projects|portfolio)",
            "certifications": r"(?i)(certifications?|certificates?|licenses?)",
            "awards": r"(?i)(awards?|honors?|achievements?)"
        }
    
    def extract_text_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error extracting text from PDF: {str(e)}")
    
    def extract_text_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            docx_file = BytesIO(file_content)
            doc = docx.Document(docx_file)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error extracting text from DOCX: {str(e)}")
    
    def extract_text(self, file_content: bytes, filename: str) -> str:
        """Extract text based on file extension"""
        if filename.lower().endswith('.pdf'):
            return self.extract_text_from_pdf(file_content)
        elif filename.lower().endswith('.docx'):
            return self.extract_text_from_docx(file_content)
        else:
            raise ValueError("Unsupported file format. Please upload PDF or DOCX.")
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        # Match various phone formats
        phone_patterns = [
            r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # 123-456-7890
            r'\(\d{3}\)\s*\d{3}[-.]?\d{4}',     # (123) 456-7890
            r'\+\d{1,3}\s*\d{3}[-.]?\d{3}[-.]?\d{4}',  # +1 123-456-7890
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        
        return None
    
    def extract_linkedin(self, text: str) -> Optional[str]:
        """Extract LinkedIn URL from text"""
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+'
        matches = re.findall(linkedin_pattern, text, re.IGNORECASE)
        return matches[0] if matches else None
    
    def extract_years_of_experience(self, text: str) -> Optional[float]:
        """
        Extract years of experience from resume text
        Looks for patterns like "5 years", "3+ years", "2-4 years"
        """
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'experience[:\s]*(\d+)\+?\s*years?',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    return float(matches[0])
                except ValueError:
                    continue
        
        # Try to count job positions and estimate
        # Look for date ranges like "2019-2023" or "Jan 2019 - Dec 2023"
        date_pattern = r'(20\d{2})\s*[-–—]\s*(20\d{2}|present|current)'
        date_matches = re.findall(date_pattern, text, re.IGNORECASE)
        
        if date_matches:
            total_years = 0
            for start, end in date_matches:
                start_year = int(start)
                end_year = 2024 if end.lower() in ['present', 'current'] else int(end)
                total_years += (end_year - start_year)
            return float(total_years) if total_years > 0 else None
        
        return None
    
    def identify_sections(self, text: str) -> Dict[str, str]:
        """
        Identify and extract different sections of the resume
        """
        sections = {}
        lines = text.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line is a section header
            section_found = False
            for section_name, pattern in self.section_patterns.items():
                if re.match(pattern, line) and len(line) < 50:
                    # Save previous section
                    if current_section and current_content:
                        sections[current_section] = '\n'.join(current_content)
                    
                    # Start new section
                    current_section = section_name
                    current_content = []
                    section_found = True
                    break
            
            if not section_found and current_section:
                current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def parse_resume(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Main method to parse resume and extract all information
        """
        # Extract raw text
        raw_text = self.extract_text(file_content, filename)
        
        # Extract sections
        sections = self.identify_sections(raw_text)
        
        # Extract contact information
        contact_info = {
            "email": self.extract_email(raw_text),
            "phone": self.extract_phone(raw_text),
            "linkedin": self.extract_linkedin(raw_text)
        }
        
        # Extract years of experience
        experience_years = self.extract_years_of_experience(raw_text)
        
        return {
            "raw_text": raw_text,
            "sections": sections,
            "contact_info": contact_info,
            "experience_years": experience_years,
            "summary": sections.get("summary"),
            "experience": sections.get("experience"),
            "education": sections.get("education"),
            "skills_section": sections.get("skills"),
            "projects": sections.get("projects"),
        }
