"""
IRCTC Email Notification & E-Ticket Dispatch Service
====================================================
Dispatches official IRCTC booking confirmation emails with attached
printable Electronic Reservation Slips (ERS) via free Gmail SMTP.
"""

import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, Any, Optional
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_name = settings.EMAIL_FROM_NAME

    def is_configured(self) -> bool:
        return bool(self.smtp_user and self.smtp_password and len(self.smtp_password.strip()) >= 8)

    async def send_ticket_email(self, booking: Dict[str, Any], recipient_email: str) -> Dict[str, Any]:
        """Sends booking confirmation email with attached E-Ticket."""
        pnr = booking.get("pnr_number", "4521896325")
        train_no = booking.get("train_number", "12951")
        train_name = booking.get("train_name", "Tejas Rajdhani Express")
        src = booking.get("source_station", "MMCT")
        dst = booking.get("destination_station", "NDLS")
        doj = booking.get("journey_date", "")

        ticket_file = settings.TICKETS_DIR / f"ERS_{pnr}.html"

        if not self.is_configured():
            logger.info(
                f"ℹ️ Gmail SMTP not configured in .env. Ticket for PNR {pnr} saved to {ticket_file}. "
                "Add SMTP_USER and SMTP_PASSWORD to .env to enable live email delivery."
            )
            return {
                "sent": False,
                "reason": "SMTP_NOT_CONFIGURED",
                "message": "E-Ticket generated and saved locally for in-app download.",
                "local_file": str(ticket_file)
            }

        try:
            msg = MIMEMultipart()
            msg["From"] = f"{self.from_name} <{self.smtp_user}>"
            msg["To"] = recipient_email
            msg["Subject"] = f"IRCTC Booking Confirmation - PNR {pnr} | Train {train_no} ({src} -> {dst})"

            # Email Body
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden;">
                <div style="background: #213d77; color: #ffffff; padding: 18px 24px;">
                    <h2 style="margin: 0; font-size: 20px;">Indian Railways / IRCTC</h2>
                    <p style="margin: 4px 0 0 0; font-size: 13px; color: #e2e8f0;">Electronic Reservation Slip (ERS) Confirmation</p>
                </div>
                <div style="padding: 24px; background: #ffffff;">
                    <p style="font-size: 15px; color: #1e293b; margin-top: 0;">
                        Dear Passenger,<br><br>
                        Your train ticket for <strong>Train #{train_no} - {train_name}</strong> has been successfully booked.
                    </p>
                    <div style="background: #f1f5f9; padding: 14px 18px; border-radius: 6px; margin: 18px 0;">
                        <div style="font-size: 11px; color: #64748b; text-transform: uppercase;">10-Digit PNR Number</div>
                        <div style="font-size: 22px; font-weight: 800; color: #213d77;">{pnr}</div>
                        <div style="font-size: 13px; color: #334155; margin-top: 6px;">
                            <strong>Route:</strong> {src} ➔ {dst} | <strong>Date:</strong> {doj} | <strong>Status:</strong> <span style="color: #16a34a; font-weight: bold;">CONFIRMED (CNF)</span>
                        </div>
                    </div>
                    <p style="font-size: 13px; color: #475569;">
                        Your official printable ticket (with QR code and passenger coach/berth details) is attached to this email. You may also view and print it anytime inside the IRCTC AI Portal under <strong>My Bookings</strong>.
                    </p>
                    <div style="margin-top: 24px; font-size: 11px; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 12px;">
                        This is an automated system confirmation from the IRCTC Multi-Agent Railway System. Please do not reply directly to this email.
                    </div>
                </div>
            </div>
            """
            msg.attach(MIMEText(html_body, "html"))

            # Attach ERS Ticket File
            if ticket_file.exists():
                with open(ticket_file, "rb") as f:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f"attachment; filename=IRCTC_Ticket_{pnr}.html")
                msg.attach(part)

            # Send via SMTP
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.sendmail(self.smtp_user, recipient_email, msg.as_string())
            server.quit()

            logger.info(f"✅ Booking confirmation email successfully dispatched to {recipient_email} for PNR {pnr}")
            return {
                "sent": True,
                "recipient": recipient_email,
                "pnr": pnr,
                "message": "Email successfully delivered."
            }

        except Exception as e:
            logger.error(f"Failed to dispatch email for PNR {pnr}: {e}")
            return {
                "sent": False,
                "reason": str(e),
                "message": "Failed to send email. Ticket is saved locally."
            }


email_service = EmailService()
