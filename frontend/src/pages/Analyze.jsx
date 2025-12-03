import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import { resumeAPI } from '../services/api';
import toast from 'react-hot-toast';
import { 
  FileText, TrendingUp, Award, AlertCircle, 
  CheckCircle, XCircle, Briefcase, GraduationCap 
} from 'lucide-react';

const Analyze = () => {
  const { resumeId } = useParams();
  const navigate = useNavigate();
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (resumeId) {
      fetchResumeDetails();
    }
  }, [resumeId]);

  const fetchResumeDetails = async () => {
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

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getScoreBadgeColor = (score) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading resume analysis...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!resume) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12">
            <AlertCircle className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600">Resume not found</p>
          </div>
        </div>
      </div>
    );
  }

  const parsedData = resume.parsed_data || {};
  const sections = parsedData.sections || {};
  const skills = parsedData.skills || [];
  const education = parsedData.education || [];

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => navigate('/dashboard')}
            className="text-primary-600 hover:text-primary-700 mb-4"
          >
            ← Back to Dashboard
          </button>
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Resume Analysis</h1>
              <p className="text-gray-600 mt-2">{resume.filename}</p>
            </div>
            <div className={`px-6 py-3 rounded-lg ${getScoreColor(resume.quality_score)}`}>
              <div className="text-sm font-medium">Quality Score</div>
              <div className="text-3xl font-bold">{resume.quality_score?.toFixed(1)}%</div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Skills Section */}
            {skills.length > 0 && (
              <div className="card">
                <h2 className="text-xl font-bold mb-4 flex items-center">
                  <Award className="w-6 h-6 mr-2 text-primary-600" />
                  Skills Identified ({skills.length})
                </h2>
                <div className="flex flex-wrap gap-2">
                  {skills.map((skill, index) => (
                    <span
                      key={index}
                      className="px-3 py-1 bg-primary-100 text-primary-700 rounded-full text-sm"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Education Section */}
            {education.length > 0 && (
              <div className="card">
                <h2 className="text-xl font-bold mb-4 flex items-center">
                  <GraduationCap className="w-6 h-6 mr-2 text-primary-600" />
                  Education
                </h2>
                <div className="space-y-3">
                  {education.map((edu, index) => (
                    <div key={index} className="p-3 bg-gray-50 rounded-lg">
                      <p className="font-medium">{edu}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Resume Sections */}
            <div className="card">
              <h2 className="text-xl font-bold mb-4 flex items-center">
                <FileText className="w-6 h-6 mr-2 text-primary-600" />
                Resume Sections
              </h2>
              <div className="space-y-4">
                {Object.entries(sections).map(([section, content]) => (
                  <div key={section} className="border-l-4 border-primary-500 pl-4">
                    <h3 className="font-semibold text-gray-900 capitalize mb-2">
                      {section.replace(/_/g, ' ')}
                    </h3>
                    <p className="text-gray-600 text-sm whitespace-pre-wrap">
                      {typeof content === 'string' 
                        ? content.substring(0, 300) + (content.length > 300 ? '...' : '')
                        : JSON.stringify(content, null, 2).substring(0, 300)
                      }
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <div className="card">
              <h3 className="font-bold mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <button
                  onClick={() => navigate(`/match/${resumeId}`)}
                  className="w-full btn-primary"
                >
                  Match with Jobs
                </button>
                <button
                  onClick={() => navigate(`/improve/${resumeId}`)}
                  className="w-full btn-outline"
                >
                  Get Improvements
                </button>
              </div>
            </div>

            {/* Resume Stats */}
            <div className="card">
              <h3 className="font-bold mb-4">Resume Stats</h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Total Skills</span>
                  <span className="font-semibold">{skills.length}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Sections</span>
                  <span className="font-semibold">{Object.keys(sections).length}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Education</span>
                  <span className="font-semibold">{education.length}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Word Count</span>
                  <span className="font-semibold">
                    {resume.raw_text ? resume.raw_text.split(/\s+/).length : 0}
                  </span>
                </div>
              </div>
            </div>

            {/* Upload Date */}
            <div className="card">
              <h3 className="font-bold mb-4">Details</h3>
              <div className="space-y-2 text-sm">
                <div>
                  <span className="text-gray-600">Uploaded:</span>
                  <p className="font-medium">
                    {new Date(resume.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analyze;
