from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from uuid import UUID
import requests
from ..database import get_db
from ..models import Court
from ..schemas import CourtCreate, CourtResponse
from ..auth import get_current_user, get_current_admin_user
from ..config import settings

router = APIRouter(prefix="/courts", tags=["courts"])

@router.get("/", response_model=List[CourtResponse])
def get_courts(
    city: Optional[str] = Query(None, description="Filter courts by city"),
    latitude: Optional[float] = Query(None, description="User latitude for distance calculation"),
    longitude: Optional[float] = Query(None, description="User longitude for distance calculation"),
    radius_km: Optional[float] = Query(10.0, description="Search radius in kilometers"),
    db: Session = Depends(get_db)
):
    """Get all courts, optionally filtered by city or location."""
    query = db.query(Court)
    
    if city:
        query = query.filter(Court.city.ilike(f"%{city}%"))
    
    courts = query.all()
    
    # If coordinates provided, could add distance calculation here
    # For now, just return all matching courts
    return courts

@router.get("/{court_id}", response_model=CourtResponse)
def get_court(court_id: UUID, db: Session = Depends(get_db)):
    """Get a specific court by ID."""
    court = db.query(Court).filter(Court.id == court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Court not found"
        )
    return court

@router.post("/", response_model=CourtResponse)
def create_court(
    court_data: CourtCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user)
):
    """Create a new court (admin only)."""
    # If coordinates not provided, try to geocode the address
    if not court_data.latitude or not court_data.longitude:
        coords = geocode_address(f"{court_data.address}, {court_data.city}")
        if coords:
            court_data.latitude = coords['lat']
            court_data.longitude = coords['lng']
    
    db_court = Court(**court_data.dict())
    db.add(db_court)
    db.commit()
    db.refresh(db_court)
    return db_court

@router.get("/search/nearby")
def search_nearby_courts(
    latitude: float = Query(..., description="User latitude"),
    longitude: float = Query(..., description="User longitude"),
    radius_km: float = Query(10.0, description="Search radius in kilometers"),
    db: Session = Depends(get_db)
):
    """Search for courts near a specific location."""
    # Simple distance calculation (for production, use PostGIS or similar)
    courts = db.query(Court).filter(
        Court.latitude.isnot(None),
        Court.longitude.isnot(None)
    ).all()
    
    nearby_courts = []
    for court in courts:
        distance = calculate_distance(
            latitude, longitude,
            court.latitude, court.longitude
        )
        if distance <= radius_km:
            court_dict = {
                "id": court.id,
                "name": court.name,
                "address": court.address,
                "city": court.city,
                "latitude": court.latitude,
                "longitude": court.longitude,
                "surface_type": court.surface_type,
                "num_courts": court.num_courts,
                "is_public": court.is_public,
                "created_at": court.created_at,
                "distance_km": round(distance, 2)
            }
            nearby_courts.append(court_dict)
    
    # Sort by distance
    nearby_courts.sort(key=lambda x: x['distance_km'])
    return nearby_courts

def geocode_address(address: str) -> Optional[dict]:
    """Geocode an address using Google Maps API."""
    if not settings.google_maps_api_key:
        return None
    
    try:
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': settings.google_maps_api_key
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data['status'] == 'OK' and data['results']:
            location = data['results'][0]['geometry']['location']
            return {
                'lat': location['lat'],
                'lng': location['lng']
            }
    except Exception as e:
        print(f"Geocoding error: {e}")
    
    return None

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula."""
    import math
    
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of earth in kilometers
    r = 6371
    
    return c * r
