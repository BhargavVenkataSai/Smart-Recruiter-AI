# API Documentation - SmartRecruit AI

## Base URL
```
Development: http://localhost:8000
Production: https://your-api-domain.com
```

## Authentication

All authenticated endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Login
```http
POST /api/auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Resume Management

#### Upload Resume
```http
POST /api/resume/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**Form Data:**
- `file`: Resume file (PDF or DOCX, max 10MB)

**Response (201):**
```json
{
  "id": 1,
  "user_id": 1,
  "filename": "resume.pdf",
  "raw_text": "Full resume text...",
  "parsed_data": {
    "skills": ["Python", "FastAPI", "React"],
    "experience_years": 5,
    "education": ["Bachelor's in Computer Science"],
    "contact_info": {
      "email": "candidate@email.com",
      "phone": "123-456-7890"
    },
    "sections": {
      "summary": "...",
      "experience": "...",
      "education": "..."
    }
  },
  "quality_score": 85.5,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### Get Resume
```http
GET /api/resume/{resume_id}
Authorization: Bearer <token>
```

#### List Resumes
```http
GET /api/resume/?skip=0&limit=10
Authorization: Bearer <token>
```

#### Get Quality Score
```http
GET /api/resume/{resume_id}/quality-score
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "overall_score": 85.5,
  "completeness_score": 90.0,
  "formatting_score": 80.0,
  "content_score": 85.0,
  "keyword_score": 87.0,
  "details": {
    "completeness": {...},
    "formatting": {...},
    "content": {...},
    "keyword": {...}
  },
  "grade": "B",
  "recommendations": [
    "Add missing required sections: projects",
    "Use more bullet points to improve readability"
  ]
}
```

### Job Analysis

#### Match Job Description
```http
POST /api/analyze/match
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "resume_id": 1,
  "job_description": "Looking for a Python developer with 3+ years...",
  "job_title": "Senior Python Developer",
  "company_name": "Tech Corp"
}
```

**Response (200):**
```json
{
  "match_score": 82.5,
  "semantic_score": 85.0,
  "skill_score": 78.0,
  "matched_skills": ["Python", "FastAPI", "Docker"],
  "missing_skills": ["Kubernetes", "AWS"],
  "gap_analysis": {
    "coverage_percentage": 75.0,
    "matched_count": 8,
    "missing_count": 2,
    "critical_missing": ["Kubernetes"],
    "recommended_missing": ["AWS"],
    "category_gaps": {...}
  },
  "recommendations": [
    "✅ Good match. Consider highlighting relevant experience",
    "📚 Recommended skills to learn: Kubernetes, AWS"
  ]
}
```

#### AI Improvement Suggestions
```http
POST /api/analyze/improve
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "resume_id": 1,
  "section": "experience",
  "content": "Worked on backend development",
  "tone": "professional"
}
```

**Response (200):**
```json
{
  "original": "Worked on backend development",
  "improved": "Developed and maintained scalable backend services using Python and FastAPI, improving system performance by 40%",
  "suggestions": [
    "Added strong action verb",
    "Included quantifiable metrics",
    "Made more specific and impactful"
  ],
  "changes_made": [
    "Changed 'Worked on' to 'Developed and maintained'",
    "Added performance metric"
  ]
}
```

#### ATS Compatibility Check
```http
POST /api/analyze/ats-check?resume_id=1
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "ats_score": 88.5,
  "issues": [
    {
      "type": "formatting",
      "severity": "medium",
      "issue": "Special characters found",
      "description": "Characters like •, ◦ may not render correctly",
      "recommendation": "Use standard bullets (-, *)"
    }
  ],
  "severity_breakdown": {
    "critical": 0,
    "high": 0,
    "medium": 2,
    "low": 1
  },
  "recommendations": [
    "⚠️ Use standard bullets (-, *) or remove special characters",
    "✅ Your resume is highly ATS-compatible!"
  ],
  "total_issues": 3,
  "status": "Good"
}
```

#### Analysis History
```http
GET /api/analyze/history?skip=0&limit=20
Authorization: Bearer <token>
```

### Batch Job Analysis

#### Batch Analyze Jobs
```http
POST /api/jobs/batch-analyze
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "resume_id": 1,
  "jobs": [
    {
      "title": "Senior Python Developer",
      "company": "Tech Corp",
      "description": "Looking for Python expert..."
    },
    {
      "title": "Full Stack Engineer",
      "company": "Startup Inc",
      "description": "Need React and Python skills..."
    }
  ]
}
```

**Response (200):**
```json
{
  "results": [
    {
      "job_title": "Senior Python Developer",
      "company": "Tech Corp",
      "match_score": 85.5,
      "matched_skills": ["Python", "FastAPI"],
      "missing_skills": ["Kubernetes"],
      "rank": 1
    },
    {
      "job_title": "Full Stack Engineer",
      "company": "Startup Inc",
      "match_score": 78.0,
      "matched_skills": ["Python", "React"],
      "missing_skills": ["Node.js"],
      "rank": 2
    }
  ],
  "total_jobs": 2,
  "average_match_score": 81.75
}
```

#### Export Jobs CSV
```http
GET /api/jobs/export/csv?resume_id=1
Authorization: Bearer <token>
```

Returns CSV file with job match results.

### User Analytics

#### Get Profile
```http
GET /api/user/profile
Authorization: Bearer <token>
```

#### Analytics Dashboard
```http
GET /api/user/analytics/dashboard
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "summary": {
    "total_resumes": 5,
    "total_analyses": 23,
    "total_jobs_analyzed": 45,
    "avg_quality_score": 82.5,
    "avg_match_score": 75.8
  },
  "skills_distribution": [
    {"skill": "Python", "count": 15},
    {"skill": "React", "count": 12}
  ],
  "top_missing_skills": [
    {"skill": "Kubernetes", "count": 8},
    {"skill": "AWS", "count": 6}
  ],
  "match_score_trend": [
    {"date": "2024-01-01", "avg_score": 75.0, "count": 3}
  ]
}
```

#### Skills Gap Analysis
```http
GET /api/user/analytics/skills-gap
Authorization: Bearer <token>
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid file format. Please upload PDF or DOCX."
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Resume not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error processing resume: <error message>"
}
```

## Rate Limiting

- Anonymous: 100 requests/hour
- Authenticated: 1000 requests/hour

## Pagination

List endpoints support pagination:
- `skip`: Number of records to skip (default: 0)
- `limit`: Maximum records to return (default: 10, max: 100)

Example:
```http
GET /api/resume/?skip=10&limit=20
```
