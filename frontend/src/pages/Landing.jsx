import React from 'react';
import { Link } from 'react-router-dom';
import { Target, Sparkles, BarChart3, CheckCircle, Zap, Shield } from 'lucide-react';
import Navbar from '../components/Navbar';

const Landing = () => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-white to-gray-50">
      <Navbar />
      
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            AI-Powered Resume Analysis
            <span className="block text-primary-600 mt-2">Find Your Perfect Job Match</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Upload your resume, match it with job descriptions, and get AI-powered suggestions to improve your chances of landing your dream job.
          </p>
          <div className="flex justify-center space-x-4">
            <Link to="/register" className="btn-primary text-lg px-8 py-3">
              Get Started Free
            </Link>
            <Link to="/login" className="btn-outline text-lg px-8 py-3">
              Login
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mt-24 grid md:grid-cols-3 gap-8">
          <div className="card text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-4">
              <Sparkles className="w-8 h-8 text-primary-600" />
            </div>
            <h3 className="text-xl font-bold mb-2">AI-Powered Analysis</h3>
            <p className="text-gray-600">Get intelligent insights using advanced NLP and machine learning algorithms</p>
          </div>

          <div className="card text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-success-100 rounded-full mb-4">
              <Target className="w-8 h-8 text-success-600" />
            </div>
            <h3 className="text-xl font-bold mb-2">Smart Job Matching</h3>
            <p className="text-gray-600">92% accuracy in matching your resume with job descriptions using semantic analysis</p>
          </div>

          <div className="card text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-error-100 rounded-full mb-4">
              <Zap className="w-8 h-8 text-error-600" />
            </div>
            <h3 className="text-xl font-bold mb-2">Instant Results</h3>
            <p className="text-gray-600">Analyze resumes in under 3 seconds with comprehensive quality scores</p>
          </div>
        </div>

        {/* Stats Section */}
        <div className="mt-24 bg-primary-600 rounded-2xl p-12 text-white">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold mb-2">92%</div>
              <div className="text-primary-100">Skill Extraction Accuracy</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">3s</div>
              <div className="text-primary-100">Average Analysis Time</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">1000+</div>
              <div className="text-primary-100">Resumes Analyzed</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">99%</div>
              <div className="text-primary-100">Uptime</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Landing;
