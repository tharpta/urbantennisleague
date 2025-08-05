# Urban Tennis League Platform

A comprehensive tennis league management platform built with FastAPI backend and React frontend.

## Features

- **League Management**: Create and manage tennis leagues across urban centers
- **Division System**: Automatic player division based on NTRP ratings
- **Match Scheduling**: Player-driven match scheduling and coordination
- **Score Reporting**: Easy score submission with dispute resolution
- **Rankings System**: NTRP-style hybrid ranking with real-time updates
- **Payment Integration**: Stripe-powered registration fee processing
- **Admin Dashboard**: Complete league and player management tools
- **Mobile Responsive**: Works seamlessly on desktop and mobile devices

## Tech Stack

### Backend
- **FastAPI** (Python 3.11+) - Modern, fast web framework
- **PostgreSQL** - Primary database with SQLAlchemy ORM
- **Redis** - Caching and session management
- **Alembic** - Database migrations
- **JWT Authentication** - Secure user authentication
- **Stripe API** - Payment processing
- **AWS S3** - File storage for profile pictures
- **AWS SES** - Email notifications
- **Firebase** - Push notifications

### Frontend
- **React 18** - Modern React with hooks
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **React Query** - Server state management
- **React Router** - Client-side routing
- **Axios** - HTTP client

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd urbantennisleague
   ```

2. **Set up Python environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database and API credentials
   ```

4. **Set up database**
   ```bash
   # Create PostgreSQL database
   createdb urbantennisleague
   
   # Run migrations
   alembic upgrade head
   ```

5. **Start the backend server**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure environment**
   ```bash
   # Create .env file in frontend directory
   echo "REACT_APP_API_URL=http://localhost:8000" > .env
   ```

3. **Start the development server**
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

## Environment Variables

### Backend (.env)
```env
# Database
DATABASE_URL=postgresql://username:password@localhost/urbantennisleague
REDIS_URL=redis://localhost:6379

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AWS
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_REGION=us-west-2
S3_BUCKET_NAME=urbantennisleague-uploads

# Stripe
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret

# Google Maps
GOOGLE_MAPS_API_KEY=your-google-maps-api-key

# Firebase
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json

# Email (AWS SES)
SES_REGION=us-west-2
FROM_EMAIL=noreply@urbantennisleague.com
```

### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key
REACT_APP_GOOGLE_MAPS_API_KEY=your-google-maps-api-key
```

## API Documentation

The API follows RESTful conventions and includes the following main endpoints:

### Authentication
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user

### Leagues
- `GET /leagues` - List all leagues
- `POST /leagues` - Create league (admin)
- `GET /leagues/{id}/divisions` - Get league divisions
- `POST /leagues/{id}/join` - Join a league

### Matches
- `GET /matches/user/matches` - Get user's matches
- `POST /matches` - Create a match
- `POST /matches/{id}/score` - Submit match score
- `POST /matches/{id}/dispute` - File a dispute

### Rankings
- `GET /rankings/divisions/{id}` - Get division rankings
- `GET /rankings/user/stats` - Get user statistics

### Payments
- `POST /payments/session` - Create Stripe checkout session
- `GET /payments/status/{id}` - Get payment status

## Database Schema

The platform uses a PostgreSQL database with the following main tables:

- **users** - User accounts and profiles
- **leagues** - Tennis league information
- **divisions** - League divisions by skill level
- **matches** - Match scheduling and results
- **scores** - Match score submissions
- **disputes** - Score dispute management
- **rankings** - Player rankings and statistics
- **payments** - Payment records
- **courts** - Tennis court locations

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Backend Deployment (AWS)
1. Configure AWS credentials
2. Set up RDS PostgreSQL instance
3. Set up ElastiCache Redis instance
4. Deploy using AWS ECS/Fargate or Elastic Beanstalk
5. Configure environment variables in deployment

### Frontend Deployment
1. Build the production bundle:
   ```bash
   npm run build
   ```
2. Deploy to AWS S3 + CloudFront or Netlify/Vercel

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please contact the development team or create an issue in the repository.
