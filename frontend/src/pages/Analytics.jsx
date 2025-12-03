import React, { useState, useEffect } from 'react';
import Navbar from '../components/Navbar';
import { userAPI, analysisAPI } from '../services/api';
import toast from 'react-hot-toast';
import { 
  TrendingUp, FileText, Briefcase, Award, 
  Calendar, BarChart3 
} from 'lucide-react';

const Analytics = () => {
  const [analytics, setAnalytics] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
    fetchHistory();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await userAPI.getAnalyticsDashboard();
      setAnalytics(response.data);
    } catch (error) {
      toast.error('Failed to load analytics');
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await analysisAPI.getHistory(0, 10);
      setHistory(response.data);
    } catch (error) {
      console.error('Failed to load history:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading analytics...</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
          <p className="text-gray-600 mt-2">Track your resume optimization progress</p>
        </div>

        {/* Stats Cards */}
        {analytics && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Resumes</p>
                  <p className="text-3xl font-bold text-gray-900 mt-1">
                    {analytics.total_resumes || 0}
                  </p>
                </div>
                <FileText className="w-12 h-12 text-primary-600 opacity-20" />
              </div>
            </div>

            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Job Matches</p>
                  <p className="text-3xl font-bold text-gray-900 mt-1">
                    {analytics.total_matches || 0}
                  </p>
                </div>
                <Briefcase className="w-12 h-12 text-green-600 opacity-20" />
              </div>
            </div>

            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Avg Quality Score</p>
                  <p className="text-3xl font-bold text-gray-900 mt-1">
                    {analytics.avg_quality_score 
                      ? `${analytics.avg_quality_score.toFixed(1)}%` 
                      : 'N/A'}
                  </p>
                </div>
                <Award className="w-12 h-12 text-yellow-600 opacity-20" />
              </div>
            </div>

            <div className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Analyses Run</p>
                  <p className="text-3xl font-bold text-gray-900 mt-1">
                    {analytics.total_analyses || 0}
                  </p>
                </div>
                <TrendingUp className="w-12 h-12 text-blue-600 opacity-20" />
              </div>
            </div>
          </div>
        )}

        {/* Recent Activity */}
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold flex items-center">
              <BarChart3 className="w-6 h-6 mr-2 text-primary-600" />
              Recent Analysis History
            </h2>
          </div>

          {history.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <Calendar className="w-16 h-16 mx-auto mb-4 text-gray-400" />
              <p>No analysis history yet. Start by analyzing a resume!</p>
            </div>
          ) : (
            <div className="space-y-4">
              {history.map((item) => (
                <div 
                  key={item.id} 
                  className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3">
                        <div className="p-2 bg-primary-100 rounded-lg">
                          <Briefcase className="w-5 h-5 text-primary-600" />
                        </div>
                        <div>
                          <h3 className="font-medium text-gray-900">
                            {item.analysis_type === 'job_match' ? 'Job Match Analysis' : 
                             item.analysis_type === 'improvement' ? 'Resume Improvement' : 
                             'ATS Check'}
                          </h3>
                          <p className="text-sm text-gray-500">
                            {new Date(item.created_at).toLocaleString()}
                          </p>
                        </div>
                      </div>
                      {item.result && (
                        <div className="mt-3 ml-14">
                          <p className="text-sm text-gray-600 line-clamp-2">
                            {typeof item.result === 'object' 
                              ? JSON.stringify(item.result).substring(0, 150) + '...'
                              : item.result.substring(0, 150) + '...'}
                          </p>
                        </div>
                      )}
                    </div>
                    {item.match_score && (
                      <div className="ml-4 text-right">
                        <div className="text-2xl font-bold text-primary-600">
                          {item.match_score.toFixed(0)}%
                        </div>
                        <div className="text-xs text-gray-500">Match Score</div>
                      </div>
                    )}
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

export default Analytics;
