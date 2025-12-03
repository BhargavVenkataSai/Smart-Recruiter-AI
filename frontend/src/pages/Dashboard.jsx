import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import FileUpload from '../components/FileUpload';
import { resumeAPI } from '../services/api';
import toast from 'react-hot-toast';
import { FileText, TrendingUp, Calendar } from 'lucide-react';

const Dashboard = () => {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchResumes();
  }, []);

  const fetchResumes = async () => {
    try {
      const response = await resumeAPI.listResumes();
      setResumes(response.data);
    } catch (error) {
      toast.error('Failed to load resumes');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (file) => {
    try {
      const response = await resumeAPI.upload(file);
      const newResume = response.data;
      setResumes([newResume, ...resumes]);
      
      // Navigate to analyze page
      setTimeout(() => {
        navigate(`/analyze/${newResume.id}`);
      }, 1000);
      
      return response; // Return response for FileUpload component
    } catch (error) {
      console.error('Upload error:', error);
      throw error; // Re-throw for FileUpload component to handle
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-success-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-error-600';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-2">Upload and analyze your resumes</p>
        </div>

        {/* Upload Section */}
        <div className="card mb-8">
          <h2 className="text-xl font-bold mb-4">Upload New Resume</h2>
          <FileUpload onFileSelect={handleFileUpload} />
        </div>

        {/* Resumes List */}
        <div className="card">
          <h2 className="text-xl font-bold mb-4">Your Resumes</h2>
          
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            </div>
          ) : resumes.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <FileText className="w-16 h-16 mx-auto mb-4 text-gray-400" />
              <p>No resumes uploaded yet. Upload one to get started!</p>
            </div>
          ) : (
            <div className="space-y-4">
              {resumes.map((resume) => (
                <div key={resume.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3">
                        <FileText className="w-6 h-6 text-primary-600" />
                        <div>
                          <h3 className="font-medium text-gray-900">{resume.filename}</h3>
                          <div className="flex items-center space-x-4 mt-1 text-sm text-gray-500">
                            <span className="flex items-center">
                              <Calendar className="w-4 h-4 mr-1" />
                              {new Date(resume.created_at).toLocaleDateString()}
                            </span>
                            {resume.quality_score && (
                              <span className="flex items-center">
                                <TrendingUp className="w-4 h-4 mr-1" />
                                Quality: <span className={`ml-1 font-medium ${getScoreColor(resume.quality_score)}`}>
                                  {resume.quality_score.toFixed(1)}%
                                </span>
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                    
                    <div className="flex space-x-2">
                      <button
                        onClick={() => navigate(`/analyze/${resume.id}`)}
                        className="btn-primary text-sm px-4 py-2"
                      >
                        View Analysis
                      </button>
                      <button
                        onClick={() => navigate(`/match/${resume.id}`)}
                        className="btn-outline text-sm px-4 py-2"
                      >
                        Match Job
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
