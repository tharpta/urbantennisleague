from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from uuid import UUID
import stripe
from ..database import get_db
from ..models import Payment, League, User, PaymentStatus
from ..schemas import PaymentCreate, PaymentResponse, StripeSessionResponse
from ..auth import get_current_user
from ..config import settings

# Configure Stripe
stripe.api_key = settings.stripe_secret_key

router = APIRouter(prefix="/payments", tags=["payments"])

@router.post("/session", response_model=StripeSessionResponse)
def create_payment_session(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a Stripe Checkout session for league payment."""
    # Verify league exists
    league = db.query(League).filter(League.id == payment_data.league_id).first()
    if not league:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="League not found"
        )
    
    # Check if user already paid for this league
    existing_payment = db.query(Payment).filter(
        Payment.user_id == current_user.id,
        Payment.league_id == payment_data.league_id,
        Payment.status == PaymentStatus.PAID
    ).first()
    
    if existing_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already paid for this league"
        )
    
    try:
        # Create Stripe Checkout Session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': f'{league.name} Registration',
                        'description': f'Registration fee for {league.name} tennis league'
                    },
                    'unit_amount': int(payment_data.amount * 100),  # Convert to cents
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f"{settings.cors_origins[0]}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.cors_origins[0]}/payment/cancel",
            metadata={
                'user_id': str(current_user.id),
                'league_id': str(payment_data.league_id),
                'amount': str(payment_data.amount)
            }
        )
        
        # Create payment record
        payment = Payment(
            user_id=current_user.id,
            league_id=payment_data.league_id,
            amount=payment_data.amount,
            status=PaymentStatus.PAID,  # Will be updated by webhook
            stripe_session_id=session.id
        )
        db.add(payment)
        db.commit()
        
        return StripeSessionResponse(
            session_id=session.id,
            url=session.url
        )
        
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )

@router.get("/status/{session_id}", response_model=PaymentResponse)
def get_payment_status(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get payment status by Stripe session ID."""
    payment = db.query(Payment).filter(
        Payment.stripe_session_id == session_id,
        Payment.user_id == current_user.id
    ).first()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return payment

@router.get("/user/payments", response_model=List[PaymentResponse])
def get_user_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all payments for the current user."""
    payments = db.query(Payment).filter(Payment.user_id == current_user.id).all()
    return payments

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe webhook events."""
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Update payment status
        payment = db.query(Payment).filter(
            Payment.stripe_session_id == session['id']
        ).first()
        
        if payment:
            payment.status = PaymentStatus.PAID
            payment.stripe_payment_intent_id = session.get('payment_intent')
            db.commit()
    
    elif event['type'] == 'payment_intent.payment_failed':
        # Handle failed payment
        payment_intent = event['data']['object']
        # Could update payment status to failed if needed
        pass
    
    return {"status": "success"}
