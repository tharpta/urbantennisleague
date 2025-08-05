import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { matchesAPI, usersAPI } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';
import { 
  CalendarIcon, 
  ClockIcon,
  TrophyIcon,
  ExclamationTriangleIcon,
  PlusIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';

interface ScoreModalProps {
  match: any;
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (matchId: string, scoreData: any) => void;
}

const ScoreModal: React.FC<ScoreModalProps> = ({ match, isOpen, onClose, onSubmit }) => {
  const [scoreString, setScoreString] = useState('');
  const [winnerId, setWinnerId] = useState('');
  const { user } = useAuth();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!scoreString.trim() || !winnerId) {
      toast.error('Please enter score and select winner');
      return;
    }
    onSubmit(match.id, { score_string: scoreString, winner_id: winnerId });
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div className="mt-3">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Submit Match Score</h3>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Score (e.g., "6-4, 6-3" or "6-4, 3-6, 6-2")
              </label>
              <input
                type="text"
                value={scoreString}
                onChange={(e) => setScoreString(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                placeholder="Enter match score"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Winner
              </label>
              <select
                value={winnerId}
                onChange={(e) => setWinnerId(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                required
              >
                <option value="">Select winner</option>
                <option value={match.player1_id}>
                  {match.player1_id === user?.id ? 'Me' : 'Opponent'}
                </option>
                <option value={match.player2_id}>
                  {match.player2_id === user?.id ? 'Me' : 'Opponent'}
                </option>
              </select>
            </div>

            <div className="flex space-x-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="flex-1 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="flex-1 px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700"
              >
                Submit Score
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

interface DisputeModalProps {
  match: any;
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (matchId: string, reason: string) => void;
}

const DisputeModal: React.FC<DisputeModalProps> = ({ match, isOpen, onClose, onSubmit }) => {
  const [reason, setReason] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!reason.trim()) {
      toast.error('Please enter a reason for the dispute');
      return;
    }
    onSubmit(match.id, reason);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div className="mt-3">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Dispute Match Score</h3>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Reason for dispute
              </label>
              <textarea
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                placeholder="Explain why you're disputing this score..."
                required
              />
            </div>

            <div className="flex space-x-3 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="flex-1 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="flex-1 px-4 py-2 text-sm font-medium text-white bg-red-600 border border-transparent rounded-md hover:bg-red-700"
              >
                File Dispute
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

const Matches: React.FC = () => {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [selectedMatch, setSelectedMatch] = useState<any>(null);
  const [showScoreModal, setShowScoreModal] = useState(false);
  const [showDisputeModal, setShowDisputeModal] = useState(false);

  const { data: matches, isLoading } = useQuery(
    'userMatches',
    () => matchesAPI.getUserMatches().then(res => res.data)
  );

  const submitScoreMutation = useMutation(
    ({ matchId, scoreData }: { matchId: string; scoreData: any }) => 
      matchesAPI.submitScore(matchId, scoreData),
    {
      onSuccess: () => {
        toast.success('Score submitted successfully!');
        queryClient.invalidateQueries('userMatches');
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to submit score');
      }
    }
  );

  const disputeMatchMutation = useMutation(
    ({ matchId, reason }: { matchId: string; reason: string }) => 
      matchesAPI.createDispute(matchId, { match_id: matchId, reason }),
    {
      onSuccess: () => {
        toast.success('Dispute filed successfully!');
        queryClient.invalidateQueries('userMatches');
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to file dispute');
      }
    }
  );

  const handleSubmitScore = (matchId: string, scoreData: any) => {
    submitScoreMutation.mutate({ matchId, scoreData });
  };

  const handleDispute = (matchId: string, reason: string) => {
    disputeMatchMutation.mutate({ matchId, reason });
  };

  const getMatchStatus = (match: any) => {
    switch (match.status) {
      case 'scheduled':
        return { color: 'bg-yellow-100 text-yellow-800', text: 'Scheduled' };
      case 'completed':
        return { color: 'bg-green-100 text-green-800', text: 'Completed' };
      case 'disputed':
        return { color: 'bg-red-100 text-red-800', text: 'Disputed' };
      default:
        return { color: 'bg-gray-100 text-gray-800', text: 'Unknown' };
    }
  };

  const canSubmitScore = (match: any) => {
    return match.status === 'scheduled';
  };

  const canDispute = (match: any) => {
    return match.status === 'completed' && match.winner_id !== user?.id;
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="animate-pulse">
            <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
            <div className="space-y-4">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="bg-white shadow rounded-lg p-6">
                  <div className="h-6 bg-gray-200 rounded mb-4"></div>
                  <div className="h-4 bg-gray-200 rounded mb-2"></div>
                  <div className="h-4 bg-gray-200 rounded w-2/3"></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  const upcomingMatches = matches?.filter((match: any) => match.status === 'scheduled') || [];
  const completedMatches = matches?.filter((match: any) => match.status === 'completed') || [];
  const disputedMatches = matches?.filter((match: any) => match.status === 'disputed') || [];

  return (
    <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <div className="px-4 py-6 sm:px-0">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">My Matches</h1>
          <p className="mt-2 text-gray-600">
            View and manage your tennis matches
          </p>
        </div>

        {/* Match Sections */}
        <div className="space-y-8">
          {/* Upcoming Matches */}
          <div>
            <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
              <ClockIcon className="h-6 w-6 mr-2 text-yellow-500" />
              Upcoming Matches ({upcomingMatches.length})
            </h2>
            
            {upcomingMatches.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {upcomingMatches.map((match: any) => {
                  const status = getMatchStatus(match);
                  return (
                    <div key={match.id} className="bg-white shadow rounded-lg p-6">
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center">
                          <CalendarIcon className="h-5 w-5 text-gray-400 mr-2" />
                          <span className="text-sm text-gray-600">
                            {match.scheduled_date ? formatDate(match.scheduled_date) : 'Date TBD'}
                          </span>
                        </div>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.text}
                        </span>
                      </div>
                      
                      <div className="mb-4">
                        <p className="font-medium text-gray-900">
                          vs Opponent
                        </p>
                        <p className="text-sm text-gray-500">
                          {match.match_type === 'singles' ? 'Singles' : 'Doubles'} Match
                        </p>
                      </div>

                      {canSubmitScore(match) && (
                        <button
                          onClick={() => {
                            setSelectedMatch(match);
                            setShowScoreModal(true);
                          }}
                          className="w-full bg-primary-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-primary-700"
                        >
                          Submit Score
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-8 bg-white rounded-lg shadow">
                <ClockIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No upcoming matches</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Join a league to start playing matches.
                </p>
              </div>
            )}
          </div>

          {/* Completed Matches */}
          <div>
            <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
              <CheckCircleIcon className="h-6 w-6 mr-2 text-green-500" />
              Completed Matches ({completedMatches.length})
            </h2>
            
            {completedMatches.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {completedMatches.map((match: any) => {
                  const status = getMatchStatus(match);
                  const isWinner = match.winner_id === user?.id;
                  return (
                    <div key={match.id} className="bg-white shadow rounded-lg p-6">
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center">
                          <TrophyIcon className={`h-5 w-5 mr-2 ${isWinner ? 'text-yellow-500' : 'text-gray-400'}`} />
                          <span className="text-sm text-gray-600">
                            {match.completed_at ? formatDate(match.completed_at) : 'Recently completed'}
                          </span>
                        </div>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.text}
                        </span>
                      </div>
                      
                      <div className="mb-4">
                        <p className="font-medium text-gray-900">
                          vs Opponent
                        </p>
                        <p className="text-sm text-gray-500 mb-2">
                          {match.match_type === 'singles' ? 'Singles' : 'Doubles'} Match
                        </p>
                        {match.score && (
                          <p className="text-sm font-medium text-gray-900">
                            Score: {match.score}
                          </p>
                        )}
                        <p className={`text-sm font-medium ${isWinner ? 'text-green-600' : 'text-red-600'}`}>
                          {isWinner ? 'You Won!' : 'You Lost'}
                        </p>
                      </div>

                      {canDispute(match) && (
                        <button
                          onClick={() => {
                            setSelectedMatch(match);
                            setShowDisputeModal(true);
                          }}
                          className="w-full bg-red-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-red-700"
                        >
                          Dispute Score
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-8 bg-white rounded-lg shadow">
                <CheckCircleIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No completed matches</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Completed matches will appear here.
                </p>
              </div>
            )}
          </div>

          {/* Disputed Matches */}
          {disputedMatches.length > 0 && (
            <div>
              <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                <ExclamationTriangleIcon className="h-6 w-6 mr-2 text-red-500" />
                Disputed Matches ({disputedMatches.length})
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {disputedMatches.map((match: any) => {
                  const status = getMatchStatus(match);
                  return (
                    <div key={match.id} className="bg-white shadow rounded-lg p-6 border-l-4 border-red-500">
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center">
                          <ExclamationTriangleIcon className="h-5 w-5 text-red-500 mr-2" />
                          <span className="text-sm text-gray-600">
                            {match.completed_at ? formatDate(match.completed_at) : 'Recently completed'}
                          </span>
                        </div>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.text}
                        </span>
                      </div>
                      
                      <div className="mb-4">
                        <p className="font-medium text-gray-900">
                          vs Opponent
                        </p>
                        <p className="text-sm text-gray-500 mb-2">
                          {match.match_type === 'singles' ? 'Singles' : 'Doubles'} Match
                        </p>
                        {match.score && (
                          <p className="text-sm font-medium text-gray-900">
                            Score: {match.score}
                          </p>
                        )}
                        <p className="text-sm text-red-600 font-medium">
                          Under Review
                        </p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Modals */}
        <ScoreModal
          match={selectedMatch}
          isOpen={showScoreModal}
          onClose={() => setShowScoreModal(false)}
          onSubmit={handleSubmitScore}
        />

        <DisputeModal
          match={selectedMatch}
          isOpen={showDisputeModal}
          onClose={() => setShowDisputeModal(false)}
          onSubmit={handleDispute}
        />
      </div>
    </div>
  );
};

export default Matches;
