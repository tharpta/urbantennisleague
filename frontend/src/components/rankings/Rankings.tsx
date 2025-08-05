import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { rankingsAPI, leaguesAPI } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { 
  TrophyIcon, 
  ChartBarIcon,
  UserIcon
} from '@heroicons/react/24/outline';

const Rankings: React.FC = () => {
  const { divisionId } = useParams<{ divisionId: string }>();
  const { user } = useAuth();

  const { data: rankings, isLoading: rankingsLoading } = useQuery(
    ['rankings', divisionId],
    () => rankingsAPI.getDivisionRankings(divisionId!).then(res => res.data),
    { enabled: !!divisionId }
  );

  const { data: userStats, isLoading: statsLoading } = useQuery(
    'userStats',
    () => rankingsAPI.getUserStats().then(res => res.data)
  );

  const getRankIcon = (rank: number) => {
    if (rank === 1) return '🥇';
    if (rank === 2) return '🥈';
    if (rank === 3) return '🥉';
    return `#${rank}`;
  };

  const calculateWinPercentage = (wins: number, losses: number) => {
    const total = wins + losses;
    if (total === 0) return 0;
    return Math.round((wins / total) * 100);
  };

  const calculateSetPercentage = (setsWon: number, setsLost: number) => {
    const total = setsWon + setsLost;
    if (total === 0) return 0;
    return Math.round((setsWon / total) * 100);
  };

  if (rankingsLoading) {
    return (
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="animate-pulse">
            <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
            <div className="bg-white shadow rounded-lg p-6">
              <div className="space-y-4">
                {[...Array(8)].map((_, i) => (
                  <div key={i} className="flex items-center space-x-4">
                    <div className="h-10 w-10 bg-gray-200 rounded-full"></div>
                    <div className="flex-1 space-y-2">
                      <div className="h-4 bg-gray-200 rounded w-1/3"></div>
                      <div className="h-3 bg-gray-200 rounded w-1/4"></div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <div className="px-4 py-6 sm:px-0">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Division Rankings</h1>
          <p className="mt-2 text-gray-600">
            Current standings and player statistics
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* User Stats Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Your Stats</h2>
              
              {statsLoading ? (
                <div className="animate-pulse space-y-3">
                  {[...Array(4)].map((_, i) => (
                    <div key={i} className="h-4 bg-gray-200 rounded"></div>
                  ))}
                </div>
              ) : userStats ? (
                <div className="space-y-4">
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Current Rating</span>
                    <span className="font-medium">{user?.ntrp_rating?.toFixed(1)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Wins</span>
                    <span className="font-medium text-green-600">{userStats.wins}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Losses</span>
                    <span className="font-medium text-red-600">{userStats.losses}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Win %</span>
                    <span className="font-medium">
                      {calculateWinPercentage(userStats.wins, userStats.losses)}%
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Sets Won</span>
                    <span className="font-medium">{userStats.sets_won}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Set %</span>
                    <span className="font-medium">
                      {calculateSetPercentage(userStats.sets_won, userStats.sets_lost)}%
                    </span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-500">No stats available</p>
              )}
            </div>
          </div>

          {/* Rankings Table */}
          <div className="lg:col-span-3">
            <div className="bg-white shadow rounded-lg overflow-hidden">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Current Rankings</h2>
              </div>

              {rankings && rankings.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Rank
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Player
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Record
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Win %
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Sets
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Rating
                        </th>
                        <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Points
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {rankings.map((ranking: any, index: number) => (
                        <tr 
                          key={ranking.id}
                          className={`${
                            ranking.player.id === user?.id ? 'bg-blue-50' : 'hover:bg-gray-50'
                          }`}
                        >
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="flex items-center">
                              <span className="text-lg mr-2">
                                {getRankIcon(ranking.rank || index + 1)}
                              </span>
                              <span className="text-sm font-medium text-gray-900">
                                {ranking.rank || index + 1}
                              </span>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap">
                            <div className="flex items-center">
                              {ranking.player.profile_picture_url ? (
                                <img
                                  className="h-8 w-8 rounded-full mr-3"
                                  src={ranking.player.profile_picture_url}
                                  alt=""
                                />
                              ) : (
                                <UserIcon className="h-8 w-8 text-gray-400 mr-3" />
                              )}
                              <div>
                                <div className="text-sm font-medium text-gray-900">
                                  {ranking.player.name}
                                  {ranking.player.id === user?.id && (
                                    <span className="ml-2 text-xs text-blue-600">(You)</span>
                                  )}
                                </div>
                                <div className="text-sm text-gray-500">
                                  {ranking.player.city}
                                </div>
                              </div>
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            <span className="text-green-600 font-medium">{ranking.wins}</span>
                            <span className="text-gray-400 mx-1">-</span>
                            <span className="text-red-600 font-medium">{ranking.losses}</span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {calculateWinPercentage(ranking.wins, ranking.losses)}%
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            <span className="text-green-600">{ranking.sets_won}</span>
                            <span className="text-gray-400 mx-1">-</span>
                            <span className="text-red-600">{ranking.sets_lost}</span>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                            {ranking.player.ntrp_rating?.toFixed(1)}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {ranking.points?.toFixed(1)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="text-center py-12">
                  <ChartBarIcon className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No rankings yet</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Rankings will appear once matches are played.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Ranking System Info */}
        <div className="mt-8 bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Ranking System</h3>
          <div className="prose text-gray-600">
            <p className="mb-3">
              Rankings are calculated based on multiple factors:
            </p>
            <ul className="space-y-1 text-sm">
              <li>• <strong>Primary:</strong> Total wins in the division</li>
              <li>• <strong>Tiebreaker 1:</strong> Head-to-head record</li>
              <li>• <strong>Tiebreaker 2:</strong> Set win percentage</li>
              <li>• <strong>Tiebreaker 3:</strong> Games won percentage</li>
            </ul>
            <p className="mt-3 text-sm">
              NTRP ratings are updated after each match based on opponent strength and match results.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Rankings;
