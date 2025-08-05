from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import NotificationCreate, NotificationResponse
from ..auth import get_current_user, get_current_admin_user
from ..services.notifications import notification_service

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.post("/send", response_model=NotificationResponse)
async def send_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Send a notification to a user (admin only)."""
    # Get target user
    target_user = db.query(User).filter(User.id == notification_data.user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target user not found"
        )
    
    try:
        # Send email notification
        email_result = await notification_service.send_email(
            to_email=target_user.email,
            subject=notification_data.title,
            html_body=f"<h2>{notification_data.title}</h2><p>{notification_data.message}</p>"
        )
        
        # For push notifications, we'd need device tokens stored in the database
        # This is a simplified version
        push_result = {"success": True, "message": "Push notification would be sent if device tokens were available"}
        
        return NotificationResponse(
            success=email_result.get("success", False),
            message=f"Email: {email_result.get('message', 'Sent')}, Push: {push_result.get('message', 'Sent')}"
        )
        
    except Exception as e:
        return NotificationResponse(
            success=False,
            message=f"Failed to send notification: {str(e)}"
        )

@router.post("/test-email")
async def test_email_notification(
    current_user: User = Depends(get_current_user)
):
    """Send a test email notification to the current user."""
    try:
        result = await notification_service.send_email(
            to_email=current_user.email,
            subject="Test Notification - Urban Tennis League",
            html_body="""
            <h2>Test Notification</h2>
            <p>This is a test email from the Urban Tennis League platform.</p>
            <p>If you received this, email notifications are working correctly!</p>
            """
        )
        
        return NotificationResponse(
            success=result.get("success", False),
            message=result.get("message", "Test email sent")
        )
        
    except Exception as e:
        return NotificationResponse(
            success=False,
            message=f"Failed to send test email: {str(e)}"
        )
