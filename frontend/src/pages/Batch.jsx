import React from 'react';
import Navbar from '../components/Navbar';

const Batch = () => {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold">Batch Job Analysis</h1>
        <p className="text-gray-600 mt-2">Analyze multiple jobs at once...</p>
      </div>
    </div>
  );
};

export default Batch;
