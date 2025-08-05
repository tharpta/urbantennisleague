import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { usersAPI, rankingsAPI } from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { toast } from 'react-toastify';
import { 
  UserCircleIcon, 
  CameraIcon,
  PencilIcon,
  TrophyIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';

const Profile: React.FC = () => {
  const { user, login } = useAuth();
  const queryClient = useQueryClient();
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    city: user?.city || '',
    skill_level: user?.skill_level || 'med'
  });

  const { data: userStats, isLoading: statsLoading } = useQuery(
    'userStats',
    () => rankingsAPI.getUserStats().then(res => res.data)
  );

  const updateProfileMutation = useMutation(
    (userData: any) => usersAPI.updateCurrentUser(userData),
    {
      onSuccess: () => {
        toast.success('Profile updated successfully!');
        queryClient.invalidateQueries(['user']);
        setIsEditing(false);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to update profile');
      }
    }
  );

  const uploadPictureMutation = useMutation(
    (file: File) => usersAPI.uploadProfilePicture(file),
    {
      onSuccess: () => {
        toast.success('Profile picture updated successfully!');
        queryClient.invalidateQueries(['user']);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to upload picture');
      }
    }
  );

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateProfileMutation.mutate(formData);
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) { // 5MB limit
        toast.error('File size must be less than 5MB');
        return;
      }
      if (!file.type.startsWith('image/')) {
        toast.error('Please select an image file');
        return;
      }
      uploadPictureMutation.mutate(file);
    }
  };

  const getSkillLevelText = (level: string) => {
    switch (level) {
      case 'low': return 'Beginner (1.0-2.5 NTRP)';
      case 'med': return 'Intermediate (3.0-4.0 NTRP)';
      case 'high': return 'Advanced (4.5+ NTRP)';
      default: return 'Unknown';
    }
  };

  const calculateWinPercentage = (wins: number, losses: number) => {
    const total = wins + losses;
    if (total === 0) return 0;
    return Math.round((wins / total) * 100);
  };

  return (
    <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
      <div className="px-4 py-6 sm:px-0">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">My Profile</h1>
          <p className="mt-2 text-gray-600">
            Manage your account settings and view your tennis statistics
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Profile Information */}
          <div className="lg:col-span-2">
            <div className="bg-white shadow rounded-lg">
              <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">Profile Information</h2>
                {!isEditing && (
                  <button
                    onClick={() => setIsEditing(true)}
                    className="inline-flex items-center px-3 py-1 border border-transparent text-sm font-medium rounded-md text-primary-700 bg-primary-100 hover:bg-primary-200"
                  >
                    <PencilIcon className="h-4 w-4 mr-1" />
                    Edit
                  </button>
                )}
              </div>

              <div className="p-6">
                {isEditing ? (
                  <form onSubmit={handleSubmit} className="space-y-6">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Full Name
                      </label>
                      <input
                        type="text"
                        name="name"
                        value={formData.name}
                        onChange={handleInputChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        City
                      </label>
                      <input
                        type="text"
                        name="city"
                        value={formData.city}
                        onChange={handleInputChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Skill Level
                      </label>
                      <select
                        name="skill_level"
                        value={formData.skill_level}
                        onChange={handleInputChange}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                      >
                        <option value="low">Beginner (1.0-2.5 NTRP)</option>
                        <option value="med">Intermediate (3.0-4.0 NTRP)</option>
                        <option value="high">Advanced (4.5+ NTRP)</option>
                      </select>
                    </div>

                    <div className="flex space-x-3">
                      <button
                        type="button"
                        onClick={() => setIsEditing(false)}
                        className="flex-1 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        disabled={updateProfileMutation.isLoading}
                        className="flex-1 px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 disabled:opacity-50"
                      >
                        {updateProfileMutation.isLoading ? 'Saving...' : 'Save Changes'}
                      </button>
                    </div>
                  </form>
                ) : (
                  <div className="space-y-6">
                    <div>
                      <label className="block text-sm font-medium text-gray-500">Full Name</label>
                      <p className="mt-1 text-sm text-gray-900">{user?.name}</p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-500">Email</label>
                      <p className="mt-1 text-sm text-gray-900">{user?.email}</p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-500">City</label>
                      <p className="mt-1 text-sm text-gray-900">{user?.city || 'Not specified'}</p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-500">Skill Level</label>
                      <p className="mt-1 text-sm text-gray-900">
                        {getSkillLevelText(user?.skill_level || 'med')}
                      </p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-500">Current NTRP Rating</label>
                      <p className="mt-1 text-lg font-semibold text-gray-900">
                        {user?.ntrp_rating?.toFixed(1) || '3.0'}
                      </p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-500">Member Since</label>
                      <p className="mt-1 text-sm text-gray-900">
                        {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'Unknown'}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Profile Picture & Stats */}
          <div className="space-y-6">
            {/* Profile Picture */}
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Profile Picture</h3>
              
              <div className="flex flex-col items-center">
                <div className="relative">
                  {user?.profile_picture_url ? (
                    <img
                      src={user.profile_picture_url}
                      alt="Profile"
                      className="h-24 w-24 rounded-full object-cover"
                    />
                  ) : (
                    <UserCircleIcon className="h-24 w-24 text-gray-400" />
                  )}
                  
                  <label className="absolute bottom-0 right-0 bg-primary-600 rounded-full p-2 cursor-pointer hover:bg-primary-700">
                    <CameraIcon className="h-4 w-4 text-white" />
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleFileUpload}
                      className="hidden"
                    />
                  </label>
                </div>
                
                <p className="mt-2 text-xs text-gray-500 text-center">
                  Click camera icon to upload<br />
                  Max file size: 5MB
                </p>
              </div>
            </div>

            {/* Quick Stats */}
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Stats</h3>
              
              {statsLoading ? (
                <div className="animate-pulse space-y-3">
                  {[...Array(4)].map((_, i) => (
                    <div key={i} className="h-4 bg-gray-200 rounded"></div>
                  ))}
                </div>
              ) : userStats ? (
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <TrophyIcon className="h-5 w-5 text-yellow-500 mr-2" />
                      <span className="text-sm text-gray-600">Wins</span>
                    </div>
                    <span className="font-semibold text-green-600">{userStats.wins}</span>
                  </div>

                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <ChartBarIcon className="h-5 w-5 text-red-500 mr-2" />
                      <span className="text-sm text-gray-600">Losses</span>
                    </div>
                    <span className="font-semibold text-red-600">{userStats.losses}</span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Win Rate</span>
                    <span className="font-semibold text-gray-900">
                      {calculateWinPercentage(userStats.wins, userStats.losses)}%
                    </span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Sets Won</span>
                    <span className="font-semibold text-gray-900">{userStats.sets_won}</span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Games Won</span>
                    <span className="font-semibold text-gray-900">{userStats.games_won}</span>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-gray-500">No statistics available yet</p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile;
