import boto3
import firebase_admin
from firebase_admin import credentials, messaging
from typing import List, Optional
from uuid import UUID
from ..config import settings
import json
import os

# Initialize Firebase Admin SDK
def initialize_firebase():
    """Initialize Firebase Admin SDK if not already initialized."""
    if not firebase_admin._apps:
        if os.path.exists(settings.firebase_credentials_path):
            cred = credentials.Certificate(settings.firebase_credentials_path)
            firebase_admin.initialize_app(cred)
        else:
            print("Warning: Firebase credentials file not found")

# Initialize AWS SES
def get_ses_client():
    """Get AWS SES client."""
    return boto3.client(
        'ses',
        region_name=settings.ses_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )

class NotificationService:
    def __init__(self):
        initialize_firebase()
        self.ses_client = get_ses_client()
    
    async def send_push_notification(
        self,
        user_tokens: List[str],
        title: str,
        body: str,
        data: Optional[dict] = None
    ) -> dict:
        """Send push notification via Firebase Cloud Messaging."""
        try:
            if not user_tokens:
                return {"success": False, "message": "No device tokens provided"}
            
            message = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                tokens=user_tokens
            )
            
            response = messaging.send_multicast(message)
            
            return {
                "success": True,
                "success_count": response.success_count,
                "failure_count": response.failure_count,
                "responses": response.responses
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: Optional[str] = None
    ) -> dict:
        """Send email via AWS SES."""
        try:
            destination = {'ToAddresses': [to_email]}
            
            message = {
                'Subject': {'Data': subject, 'Charset': 'UTF-8'},
                'Body': {
                    'Html': {'Data': html_body, 'Charset': 'UTF-8'}
                }
            }
            
            if text_body:
                message['Body']['Text'] = {'Data': text_body, 'Charset': 'UTF-8'}
            
            response = self.ses_client.send_email(
                Source=settings.from_email,
                Destination=destination,
                Message=message
            )
            
            return {
                "success": True,
                "message_id": response['MessageId']
            }
        except Exception as e:
            return {"success": False, "message": str(e)}
    
    async def notify_match_scheduled(
        self,
        player1_email: str,
        player2_email: str,
        match_details: dict,
        device_tokens: Optional[List[str]] = None
    ):
        """Send notification when a match is scheduled."""
        title = "Tennis Match Scheduled"
        body = f"You have a match scheduled against {match_details.get('opponent_name', 'another player')}"
        
        # Send push notifications
        if device_tokens:
            await self.send_push_notification(
                device_tokens,
                title,
                body,
                {"type": "match_scheduled", "match_id": str(match_details.get('match_id', ''))}
            )
        
        # Send emails
        html_body = f"""
        <h2>Tennis Match Scheduled</h2>
        <p>You have a new tennis match scheduled:</p>
        <ul>
            <li><strong>Opponent:</strong> {match_details.get('opponent_name', 'N/A')}</li>
            <li><strong>Date:</strong> {match_details.get('scheduled_date', 'TBD')}</li>
            <li><strong>Division:</strong> {match_details.get('division_name', 'N/A')}</li>
            <li><strong>League:</strong> {match_details.get('league_name', 'N/A')}</li>
        </ul>
        <p>Please coordinate with your opponent to confirm the exact time and court location.</p>
        """
        
        await self.send_email(player1_email, title, html_body)
        await self.send_email(player2_email, title, html_body)
    
    async def notify_score_submitted(
        self,
        loser_email: str,
        match_details: dict,
        device_tokens: Optional[List[str]] = None
    ):
        """Send notification when a score is submitted."""
        title = "Match Score Submitted"
        body = f"A score has been submitted for your match. You have 1 week to dispute if needed."
        
        # Send push notification
        if device_tokens:
            await self.send_push_notification(
                device_tokens,
                title,
                body,
                {"type": "score_submitted", "match_id": str(match_details.get('match_id', ''))}
            )
        
        # Send email
        html_body = f"""
        <h2>Match Score Submitted</h2>
        <p>A score has been submitted for your recent tennis match:</p>
        <ul>
            <li><strong>Opponent:</strong> {match_details.get('opponent_name', 'N/A')}</li>
            <li><strong>Score:</strong> {match_details.get('score', 'N/A')}</li>
            <li><strong>Winner:</strong> {match_details.get('winner_name', 'N/A')}</li>
        </ul>
        <p><strong>Important:</strong> You have 1 week to dispute this score if you believe it's incorrect.</p>
        """
        
        await self.send_email(loser_email, title, html_body)
    
    async def notify_dispute_filed(
        self,
        admin_emails: List[str],
        match_details: dict,
        dispute_reason: str
    ):
        """Send notification to admins when a dispute is filed."""
        title = "Match Dispute Filed"
        body = f"A dispute has been filed for a match in {match_details.get('league_name', 'a league')}"
        
        html_body = f"""
        <h2>Match Dispute Filed</h2>
        <p>A dispute has been filed for the following match:</p>
        <ul>
            <li><strong>Players:</strong> {match_details.get('player1_name', 'N/A')} vs {match_details.get('player2_name', 'N/A')}</li>
            <li><strong>League:</strong> {match_details.get('league_name', 'N/A')}</li>
            <li><strong>Division:</strong> {match_details.get('division_name', 'N/A')}</li>
            <li><strong>Disputed by:</strong> {match_details.get('disputing_player_name', 'N/A')}</li>
            <li><strong>Reason:</strong> {dispute_reason}</li>
        </ul>
        <p>Please review and resolve this dispute in the admin dashboard.</p>
        """
        
        for admin_email in admin_emails:
            await self.send_email(admin_email, title, html_body)
    
    async def notify_playoff_qualification(
        self,
        player_email: str,
        league_details: dict,
        device_tokens: Optional[List[str]] = None
    ):
        """Send notification when a player qualifies for playoffs."""
        title = "Playoff Qualification!"
        body = f"Congratulations! You've qualified for the {league_details.get('league_name', 'league')} playoffs!"
        
        # Send push notification
        if device_tokens:
            await self.send_push_notification(
                device_tokens,
                title,
                body,
                {"type": "playoff_qualification", "league_id": str(league_details.get('league_id', ''))}
            )
        
        # Send email
        html_body = f"""
        <h2>Playoff Qualification!</h2>
        <p>Congratulations! You've qualified for the playoffs:</p>
        <ul>
            <li><strong>League:</strong> {league_details.get('league_name', 'N/A')}</li>
            <li><strong>Division:</strong> {league_details.get('division_name', 'N/A')}</li>
            <li><strong>Your Rank:</strong> #{league_details.get('rank', 'N/A')}</li>
            <li><strong>Wins:</strong> {league_details.get('wins', 'N/A')}</li>
        </ul>
        <p>Playoff brackets will be announced soon. Good luck!</p>
        """
        
        await self.send_email(player_email, title, html_body)

# Global notification service instance
notification_service = NotificationService()
