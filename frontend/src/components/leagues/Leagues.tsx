import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { Link } from 'react-router-dom';
import { leaguesAPI, paymentsAPI } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';
import { 
  TrophyIcon, 
  MapPinIcon, 
  CalendarIcon,
  CurrencyDollarIcon,
  UserGroupIcon
} from '@heroicons/react/24/outline';

const Leagues: React.FC = () => {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [joiningLeague, setJoiningLeague] = useState<string | null>(null);

  const { data: leagues, isLoading } = useQuery(
    'leagues',
    () => leaguesAPI.getLeagues().then(res => res.data)
  );

  const joinLeagueMutation = useMutation(
    (leagueId: string) => leaguesAPI.joinLeague(leagueId),
    {
      onSuccess: (data, leagueId) => {
        toast.success('Successfully joined league!');
        queryClient.invalidateQueries('leagues');
        setJoiningLeague(null);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to join league');
        setJoiningLeague(null);
      }
    }
  );

  const handleJoinLeague = async (league: any) => {
    setJoiningLeague(league.id);
    
    try {
      // First create payment session
      const paymentResponse = await paymentsAPI.createPaymentSession({
        league_id: league.id,
        amount: league.registration_fee
      });
      
      // Redirect to Stripe Checkout
      window.location.href = paymentResponse.data.url;
    } catch (error: any) {
      if (error.response?.status === 400 && 
          error.response?.data?.detail?.includes('Already paid')) {
        // User already paid, just join the league
        joinLeagueMutation.mutate(league.id);
      } else {
        toast.error(error.response?.data?.detail || 'Failed to create payment session');
        setJoiningLeague(null);
      }
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const isSeasonActive = (league: any) => {
    const now = new Date();
    const start = new Date(league.season_start);
    const end = new Date(league.season_end);
    return now >= start && now <= end;
  };

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="animate-pulse">
            <div className="h-8 bg-gray-200 rounded w-1/4 mb-6"></div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[...Array(6)].map((_, i) => (
                <div key={i} className="bg-white shadow rounded-lg p-6">
                  <div className="h-6 bg-gray-200 rounded mb-4"></div>
                  <div className="h-4 bg-gray-200 rounded mb-2"></div>
                  <div className="h-4 bg-gray-200 rounded mb-4"></div>
                  <div className="h-10 bg-gray-200 rounded"></div>
                </div>
              ))}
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
          <h1 className="text-3xl font-bold text-gray-900">Tennis Leagues</h1>
          <p className="mt-2 text-gray-600">
            Join competitive tennis leagues in your city
          </p>
        </div>

        {/* Leagues Grid */}
        {leagues && leagues.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {leagues.map((league: any) => (
              <div key={league.id} className="bg-white shadow rounded-lg overflow-hidden">
                <div className="p-6">
                  <div className="flex items-center mb-4">
                    <TrophyIcon className="h-8 w-8 text-yellow-500 mr-3" />
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {league.name}
                      </h3>
                      <div className="flex items-center text-sm text-gray-500">
                        <MapPinIcon className="h-4 w-4 mr-1" />
                        {league.city}
                      </div>
                    </div>
                  </div>

                  <div className="space-y-3 mb-6">
                    <div className="flex items-center text-sm text-gray-600">
                      <CalendarIcon className="h-4 w-4 mr-2" />
                      <span>
                        {formatDate(league.season_start)} - {formatDate(league.season_end)}
                      </span>
                    </div>
                    
                    <div className="flex items-center text-sm text-gray-600">
                      <CurrencyDollarIcon className="h-4 w-4 mr-2" />
                      <span>${league.registration_fee} registration fee</span>
                    </div>

                    <div className="flex items-center">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        isSeasonActive(league)
                          ? 'bg-green-100 text-green-800'
                          : league.is_active
                          ? 'bg-blue-100 text-blue-800'
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {isSeasonActive(league) 
                          ? 'Season Active' 
                          : league.is_active 
                          ? 'Registration Open' 
                          : 'Registration Closed'
                        }
                      </span>
                    </div>
                  </div>

                  <div className="flex space-x-3">
                    <Link
                      to={`/leagues/${league.id}`}
                      className="flex-1 bg-white border border-gray-300 rounded-md py-2 px-4 text-sm font-medium text-gray-700 hover:bg-gray-50 text-center"
                    >
                      View Details
                    </Link>
                    
                    {league.is_active && (
                      <button
                        onClick={() => handleJoinLeague(league)}
                        disabled={joiningLeague === league.id}
                        className="flex-1 bg-primary-600 border border-transparent rounded-md py-2 px-4 text-sm font-medium text-white hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        {joiningLeague === league.id ? (
                          <div className="flex items-center justify-center">
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                            Joining...
                          </div>
                        ) : (
                          'Join League'
                        )}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <TrophyIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No leagues available</h3>
            <p className="mt-1 text-sm text-gray-500">
              Check back later for new leagues in your area.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Leagues;
