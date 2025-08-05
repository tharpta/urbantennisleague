import React from 'react';
import './App.css';

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-green-600 mb-2">
            🎾 Urban Tennis League
          </h1>
          <p className="text-gray-600">
            Welcome to the Urban Tennis League Platform!
          </p>
        </header>
        
        <div className="max-w-md mx-auto bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-semibold mb-4">Getting Started</h2>
          <p className="text-gray-700 mb-4">
            Your Urban Tennis League platform is now running successfully!
          </p>
          <div className="space-y-2">
            <p className="text-sm text-gray-600">✅ Backend API: http://localhost:8000</p>
            <p className="text-sm text-gray-600">✅ Frontend App: http://localhost:3000</p>
            <p className="text-sm text-gray-600">✅ Database: SQLite (urbantennisleague.db)</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
