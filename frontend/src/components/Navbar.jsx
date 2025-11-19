import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { LogOut, User, BarChart3, FileText, Target } from 'lucide-react';

const Navbar = () => {
  const { isAuthenticated, logout, user } = useAuth();

  return (
    <nav className="bg-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to={isAuthenticated ? "/dashboard" : "/"} className="flex items-center space-x-2">
              <Target className="w-8 h-8 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">SmartRecruit AI</span>
            </Link>
            
            {isAuthenticated && (
              <div className="hidden md:ml-10 md:flex md:space-x-8">
                <Link to="/dashboard" className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-900 hover:text-primary-600">
                  <FileText className="w-4 h-4 mr-1" />
                  Dashboard
                </Link>
                <Link to="/batch" className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600">
                  Batch Analysis
                </Link>
                <Link to="/analytics" className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-700 hover:text-primary-600">
                  <BarChart3 className="w-4 h-4 mr-1" />
                  Analytics
                </Link>
              </div>
            )}
          </div>

          <div className="flex items-center space-x-4">
            {isAuthenticated ? (
              <>
                <Link
                  to="/profile"
                  className="flex items-center space-x-2 text-gray-700 hover:text-primary-600"
                >
                  <User className="w-5 h-5" />
                  <span className="hidden md:block text-sm font-medium">Profile</span>
                </Link>
                <button
                  onClick={logout}
                  className="flex items-center space-x-2 text-gray-700 hover:text-error-600"
                >
                  <LogOut className="w-5 h-5" />
                  <span className="hidden md:block text-sm font-medium">Logout</span>
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="text-gray-700 hover:text-primary-600 px-4 py-2 text-sm font-medium">
                  Login
                </Link>
                <Link to="/register" className="btn-primary">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
