import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { leaguesAPI } from '../../services/api';
import { 
  TrophyIcon, 
  MapPinIcon, 
  CalendarIcon,
  CurrencyDollarIcon,
  UserGroupIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';

const LeagueDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();

  const { data: league, isLoading: leagueLoading } = useQuery(
    ['league', id],
    () => leaguesAPI.getLeague(id!).then(res => res.data),
    { enabled: !!id }
  );

  const { data: divisions, isLoading: divisionsLoading } = useQuery(
    ['divisions', id],
    () => leaguesAPI.getDivisions(id!).then(res => res.data),
    { enabled: !!id }
  );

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

  if (leagueLoading) {
    return (
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="animate-pulse">
            <div className="h-8 bg-gray-200 rounded w-1/3 mb-6"></div>
            <div className="bg-white shadow rounded-lg p-6 mb-6">
              <div className="h-6 bg-gray-200 rounded mb-4"></div>
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-4 bg-gray-200 rounded mb-4"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!league) {
    return (
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="text-center">
            <h3 className="mt-2 text-sm font-medium text-gray-900">League not found</h3>
            <p className="mt-1 text-sm text-gray-500">
              The league you're looking for doesn't exist.
            </p>
            <Link
              to="/leagues"
              className="mt-3 inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
            >
              Back to Leagues
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <div className="px-4 py-6 sm:px-0">
        {/* Breadcrumb */}
        <nav className="flex mb-6" aria-label="Breadcrumb">
          <ol className="flex items-center space-x-4">
            <li>
              <Link to="/leagues" className="text-gray-400 hover:text-gray-500">
                Leagues
              </Link>
            </li>
            <li>
              <div className="flex items-center">
                <svg className="flex-shrink-0 h-5 w-5 text-gray-300" xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
                  <path d="M5.555 17.776l8-16 .894.448-8 16-.894-.448z" />
                </svg>
                <span className="ml-4 text-sm font-medium text-gray-500">{league.name}</span>
              </div>
            </li>
          </ol>
        </nav>

        {/* League Header */}
        <div className="bg-white shadow rounded-lg mb-6">
          <div className="px-6 py-6">
            <div className="flex items-center mb-4">
              <TrophyIcon className="h-10 w-10 text-yellow-500 mr-4" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">{league.name}</h1>
                <div className="flex items-center text-gray-500 mt-1">
                  <MapPinIcon className="h-5 w-5 mr-1" />
                  {league.city}
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="flex items-center">
                <CalendarIcon className="h-5 w-5 text-gray-400 mr-3" />
                <div>
                  <p className="text-sm text-gray-500">Season Duration</p>
                  <p className="font-medium text-gray-900">
                    {formatDate(league.season_start)} - {formatDate(league.season_end)}
                  </p>
                </div>
              </div>

              <div className="flex items-center">
                <CurrencyDollarIcon className="h-5 w-5 text-gray-400 mr-3" />
                <div>
                  <p className="text-sm text-gray-500">Registration Fee</p>
                  <p className="font-medium text-gray-900">${league.registration_fee}</p>
                </div>
              </div>

              <div className="flex items-center">
                <div className="mr-3">
                  <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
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
            </div>
          </div>
        </div>

        {/* Divisions */}
        <div className="bg-white shadow rounded-lg">
          <div className="px-6 py-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-6">Divisions</h2>
            
            {divisionsLoading ? (
              <div className="animate-pulse space-y-4">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="border rounded-lg p-4">
                    <div className="h-5 bg-gray-200 rounded mb-2"></div>
                    <div className="h-4 bg-gray-200 rounded w-2/3"></div>
                  </div>
                ))}
              </div>
            ) : divisions && divisions.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {divisions.map((division: any) => (
                  <div key={division.id} className="border rounded-lg p-6 hover:shadow-md transition-shadow">
                    <div className="flex items-center mb-4">
                      <UserGroupIcon className="h-6 w-6 text-primary-500 mr-3" />
                      <h3 className="text-lg font-semibold text-gray-900">{division.name}</h3>
                    </div>
                    
                    <div className="space-y-2 mb-4">
                      <p className="text-sm text-gray-600">
                        <span className="font-medium">Rating Range:</span> {division.min_rating} - {division.max_rating} NTRP
                      </p>
                      <p className="text-sm text-gray-600">
                        <span className="font-medium">Max Players:</span> {division.max_players}
                      </p>
                    </div>

                    <div className="flex space-x-3">
                      <Link
                        to={`/rankings/${division.id}`}
                        className="flex-1 bg-white border border-gray-300 rounded-md py-2 px-3 text-sm font-medium text-gray-700 hover:bg-gray-50 text-center flex items-center justify-center"
                      >
                        <ChartBarIcon className="h-4 w-4 mr-1" />
                        Rankings
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <UserGroupIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">No divisions yet</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Divisions will be created once registration opens.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* League Rules */}
        <div className="bg-white shadow rounded-lg mt-6">
          <div className="px-6 py-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">League Rules</h2>
            <div className="prose text-gray-600">
              <ul className="space-y-2">
                <li>• Season length: 8 weeks</li>
                <li>• Match format: Best of 3 sets (6-game sets)</li>
                <li>• Set tiebreak: First to 7 points</li>
                <li>• Deciding set: 10-point tiebreak</li>
                <li>• Players can only face each other twice per season</li>
                <li>• Winner must submit score within 24 hours</li>
                <li>• Loser has 1 week to dispute scores</li>
                <li>• End-of-season playoffs for qualified players</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LeagueDetail;
