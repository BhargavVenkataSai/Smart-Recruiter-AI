import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import { jobsAPI, resumeAPI } from '../services/api';
import toast from 'react-hot-toast';
import { 
  Upload, FileText, Briefcase, Download, 
  Trash2, TrendingUp, Search 
} from 'lucide-react';

const Batch = () => {
  const navigate = useNavigate();
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState('');
  const [jobDescriptions, setJobDescriptions] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [results, setResults] = useState([]);
  const [jobList, setJobList] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchResumes();
    fetchJobs();
  }, []);

  const fetchResumes = async () => {
    try {
      const response = await resumeAPI.listResumes(0, 50);
      setResumes(response.data);
    } catch (error) {
      toast.error('Failed to load resumes');
    }
  };

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const response = await jobsAPI.listJobs(null, 0, 100);
      setJobList(response.data);
    } catch (error) {
      console.error('Failed to load jobs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleBatchAnalysis = async () => {
    if (!selectedResume) {
      toast.error('Please select a resume');
      return;
    }

    if (!jobDescriptions.trim()) {
      toast.error('Please enter job descriptions');
      return;
    }

    // Split job descriptions by double newline
    const jobs = jobDescriptions
      .split('\n\n')
      .map(job => job.trim())
      .filter(job => job.length > 50);

    if (jobs.length === 0) {
      toast.error('Please enter at least one valid job description (min 50 characters)');
      return;
    }

    setAnalyzing(true);
    try {
      const response = await jobsAPI.batchAnalyze({
        resume_id: parseInt(selectedResume),
        job_descriptions: jobs
      });
      
      setResults(response.data.results || []);
      toast.success(`Analyzed ${jobs.length} job(s) successfully!`);
      
      // Refresh job list
      fetchJobs();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Batch analysis failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleExportCSV = async () => {
    try {
      const response = await jobsAPI.exportCSV(selectedResume || null);
      const blob = new Blob([response.data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `job-matches-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success('CSV exported successfully!');
    } catch (error) {
      toast.error('Failed to export CSV');
    }
  };

  const handleDeleteJob = async (jobId) => {
    if (!window.confirm('Are you sure you want to delete this job match?')) {
      return;
    }

    try {
      await jobsAPI.deleteJob(jobId);
      setJobList(jobList.filter(job => job.id !== jobId));
      toast.success('Job match deleted');
    } catch (error) {
      toast.error('Failed to delete job match');
    }
  };

  const getScoreColor = (score) => {
    if (score >= 70) return 'text-green-600 bg-green-100';
    if (score >= 50) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Batch Job Analysis</h1>
          <p className="text-gray-600 mt-2">Analyze multiple job descriptions at once</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Input Section */}
          <div className="lg:col-span-2 space-y-6">
            <div className="card">
              <h2 className="text-xl font-bold mb-4">New Batch Analysis</h2>
              
              <div className="space-y-4">
                {/* Resume Selection */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select Resume
                  </label>
                  <select
                    value={selectedResume}
                    onChange={(e) => setSelectedResume(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                    disabled={analyzing}
                  >
                    <option value="">Choose a resume...</option>
                    {resumes.map((resume) => (
                      <option key={resume.id} value={resume.id}>
                        {resume.filename}
                      </option>
                    ))}
                  </select>
                </div>

                {/* Job Descriptions Input */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Job Descriptions
                  </label>
                  <p className="text-sm text-gray-500 mb-2">
                    Paste multiple job descriptions separated by double line breaks
                  </p>
                  <textarea
                    value={jobDescriptions}
                    onChange={(e) => setJobDescriptions(e.target.value)}
                    placeholder="Paste job description 1 here...

Paste job description 2 here...

And so on..."
                    className="w-full h-64 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                    disabled={analyzing}
                  />
                </div>

                {/* Action Buttons */}
                <div className="flex space-x-3">
                  <button
                    onClick={handleBatchAnalysis}
                    disabled={analyzing || !selectedResume}
                    className="flex-1 btn-primary"
                  >
                    {analyzing ? (
                      <span className="flex items-center justify-center">
                        <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        Analyzing...
                      </span>
                    ) : (
                      <span className="flex items-center justify-center">
                        <Search className="w-5 h-5 mr-2" />
                        Analyze Jobs
                      </span>
                    )}
                  </button>
                  <button
                    onClick={handleExportCSV}
                    className="btn-outline"
                  >
                    <Download className="w-5 h-5 mr-2" />
                    Export CSV
                  </button>
                </div>
              </div>

              {/* Recent Results */}
              {results.length > 0 && (
                <div className="mt-6 pt-6 border-t">
                  <h3 className="font-bold mb-4">Latest Analysis Results</h3>
                  <div className="space-y-3">
                    {results.map((result, index) => (
                      <div key={index} className="p-4 bg-gray-50 rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">Job {index + 1}</span>
                          <span className={`px-3 py-1 rounded-full text-sm font-medium ${getScoreColor(result.match_score)}`}>
                            {result.match_score.toFixed(1)}% Match
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 line-clamp-2">
                          {result.job_title || 'No title provided'}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Sidebar - Job History */}
          <div className="space-y-6">
            <div className="card">
              <h3 className="font-bold mb-4">Previous Job Matches</h3>
              
              {loading ? (
                <div className="text-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
                </div>
              ) : jobList.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <Briefcase className="w-12 h-12 mx-auto mb-3 text-gray-400" />
                  <p className="text-sm">No job matches yet</p>
                </div>
              ) : (
                <div className="space-y-3 max-h-[600px] overflow-y-auto">
                  {jobList.map((job) => (
                    <div key={job.id} className="p-3 bg-gray-50 rounded-lg">
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex-1">
                          <h4 className="font-medium text-sm line-clamp-1">
                            {job.job_title || 'Untitled Job'}
                          </h4>
                          <p className="text-xs text-gray-500 mt-1">
                            {new Date(job.created_at).toLocaleDateString()}
                          </p>
                        </div>
                        <button
                          onClick={() => handleDeleteJob(job.id)}
                          className="p-1 hover:bg-gray-200 rounded"
                        >
                          <Trash2 className="w-4 h-4 text-gray-500" />
                        </button>
                      </div>
                      <div className={`inline-block px-2 py-1 rounded text-xs font-medium ${getScoreColor(job.match_score)}`}>
                        {job.match_score.toFixed(0)}% Match
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Batch;
