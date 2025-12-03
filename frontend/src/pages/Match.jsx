import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import { resumeAPI, analysisAPI } from '../services/api';
import toast from 'react-hot-toast';
import { 
  Briefcase, Building, FileText, CheckCircle, 
  XCircle, AlertTriangle, ArrowRight, Target 
} from 'lucide-react';

const Match = () => {
  const { resumeId } = useParams();
  const navigate = useNavigate();
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  
  // Form state
  const [jobTitle, setJobTitle] = useState('');
  const [company, setCompany] = useState('');
  const [description, setDescription] = useState('');
  
  // Results state
  const [matchResult, setMatchResult] = useState(null);

  useEffect(() => {
    if (resumeId) {
      fetchResume();
    }
  }, [resumeId]);

  const fetchResume = async () => {
    try {
      const response = await resumeAPI.getResume(resumeId);
      setResume(response.data);
    } catch (error) {
      toast.error('Failed to load resume details');
      navigate('/dashboard');
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    
    if (!description.trim()) {
      toast.error('Please enter a job description');
      return;
    }

    setAnalyzing(true);
    try {
      const response = await analysisAPI.matchJob({
        resume_id: parseInt(resumeId),
        job_title: jobTitle,
        company_name: company,
        job_description: description
      });
      
      setMatchResult(response.data);
      toast.success('Analysis complete!');
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error(error.response?.data?.detail || 'Analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-50 border-green-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    return 'text-red-600 bg-red-50 border-red-200';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex justify-center items-center h-[calc(100vh-64px)]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <div className="flex items-center space-x-2 text-sm text-gray-500 mb-2">
            <span className="cursor-pointer hover:text-primary-600" onClick={() => navigate('/dashboard')}>Dashboard</span>
            <span>/</span>
            <span>Match Job</span>
          </div>
          <h1 className="text-3xl font-bold text-gray-900">Job Match Analysis</h1>
          <p className="text-gray-600 mt-2">
            Analyzing resume: <span className="font-medium text-gray-900">{resume?.filename}</span>
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Form */}
          <div className="space-y-6">
            <div className="card">
              <h2 className="text-xl font-bold mb-6 flex items-center">
                <Briefcase className="w-5 h-5 mr-2 text-primary-600" />
                Job Details
              </h2>
              
              <form onSubmit={handleAnalyze} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Job Title <span className="text-gray-400">(Optional)</span>
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <Briefcase className="h-5 w-5 text-gray-400" />
                    </div>
                    <input
                      type="text"
                      value={jobTitle}
                      onChange={(e) => setJobTitle(e.target.value)}
                      className="pl-10 block w-full border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500"
                      placeholder="e.g. Senior Software Engineer"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Company <span className="text-gray-400">(Optional)</span>
                  </label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                      <Building className="h-5 w-5 text-gray-400" />
                    </div>
                    <input
                      type="text"
                      value={company}
                      onChange={(e) => setCompany(e.target.value)}
                      className="pl-10 block w-full border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500"
                      placeholder="e.g. Tech Corp"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Job Description <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <textarea
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      rows={12}
                      className="block w-full border-gray-300 rounded-lg focus:ring-primary-500 focus:border-primary-500"
                      placeholder="Paste the full job description here..."
                      required
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={analyzing || !description.trim()}
                  className="w-full btn-primary flex justify-center items-center py-3"
                >
                  {analyzing ? (
                    <>
                      <div className="animate-spin -ml-1 mr-3 h-5 w-5 text-white border-b-2 border-white rounded-full"></div>
                      Analyzing Match...
                    </>
                  ) : (
                    <>
                      <Target className="w-5 h-5 mr-2" />
                      Analyze Match
                    </>
                  )}
                </button>
              </form>
            </div>
          </div>

          {/* Results Section */}
          <div className="space-y-6">
            {!matchResult ? (
              <div className="card h-full flex flex-col items-center justify-center text-center p-12 text-gray-500 bg-gray-50 border-dashed">
                <Target className="w-16 h-16 mb-4 text-gray-300" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Analyze</h3>
                <p>Paste a job description and click analyze to see how well your resume matches.</p>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Overall Score */}
                <div className="card">
                  <h2 className="text-xl font-bold mb-4">Match Analysis</h2>
                  
                  <div className="flex items-center justify-center p-6 mb-6">
                    <div className={`relative w-40 h-40 rounded-full flex items-center justify-center border-8 ${getScoreColor(matchResult.match_score)}`}>
                      <div className="text-center">
                        <span className="block text-4xl font-bold text-gray-900">
                          {matchResult.match_score.toFixed(0)}%
                        </span>
                        <span className="text-sm text-gray-500">Overall Match</span>
                      </div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4 mb-6">
                    <div className="p-4 bg-gray-50 rounded-lg text-center">
                      <div className="text-2xl font-bold text-primary-600">
                        {matchResult.skill_score.toFixed(0)}%
                      </div>
                      <div className="text-sm text-gray-500">Skills Match</div>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg text-center">
                      <div className="text-2xl font-bold text-blue-600">
                        {matchResult.semantic_score.toFixed(0)}%
                      </div>
                      <div className="text-sm text-gray-500">Content Match</div>
                    </div>
                  </div>

                  {/* Recommendations */}
                  {matchResult.recommendations && matchResult.recommendations.length > 0 && (
                    <div className="mb-6">
                      <h3 className="font-bold mb-3 flex items-center">
                        <AlertTriangle className="w-5 h-5 mr-2 text-yellow-500" />
                        Recommendations
                      </h3>
                      <ul className="space-y-2">
                        {matchResult.recommendations.map((rec, idx) => (
                          <li key={idx} className="flex items-start text-sm text-gray-700 bg-yellow-50 p-3 rounded">
                            <ArrowRight className="w-4 h-4 mr-2 mt-0.5 text-yellow-600 flex-shrink-0" />
                            {rec}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>

                {/* Skills Analysis */}
                <div className="card">
                  <h3 className="font-bold mb-4">Skills Gap Analysis</h3>
                  
                  <div className="space-y-6">
                    {/* Missing Skills */}
                    <div>
                      <h4 className="text-sm font-medium text-red-600 mb-3 flex items-center">
                        <XCircle className="w-4 h-4 mr-1" />
                        Missing Skills ({matchResult.missing_skills.length})
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {matchResult.missing_skills.length > 0 ? (
                          matchResult.missing_skills.map((skill, idx) => (
                            <span key={idx} className="px-3 py-1 bg-red-50 text-red-700 rounded-full text-sm border border-red-100">
                              {skill}
                            </span>
                          ))
                        ) : (
                          <span className="text-sm text-gray-500 italic">No missing skills identified</span>
                        )}
                      </div>
                    </div>

                    {/* Matched Skills */}
                    <div>
                      <h4 className="text-sm font-medium text-green-600 mb-3 flex items-center">
                        <CheckCircle className="w-4 h-4 mr-1" />
                        Matched Skills ({matchResult.matched_skills.length})
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {matchResult.matched_skills.length > 0 ? (
                          matchResult.matched_skills.map((skill, idx) => (
                            <span key={idx} className="px-3 py-1 bg-green-50 text-green-700 rounded-full text-sm border border-green-100">
                              {skill}
                            </span>
                          ))
                        ) : (
                          <span className="text-sm text-gray-500 italic">No matching skills found</span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Match;
