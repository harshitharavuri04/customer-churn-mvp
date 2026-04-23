
import os
import sys
import time
import schedule
import logging
from datetime import datetime, timedelta
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import json

# Add reporting module to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from automated_reports import ChurnReportGenerator, EmailReporter

class ReportScheduler:
    """
    Advanced report scheduling system with email integration
    """

    def __init__(self, config_file='../config/report_config.json'):
        self.config_file = config_file
        self.load_config()
        self.setup_logging()

        # Initialize report generator and email reporter
        self.report_gen = ChurnReportGenerator(output_dir=self.config['output_directory'])
        self.email_reporter = EmailReporter(
            smtp_server=self.config['email']['smtp_server'],
            smtp_port=self.config['email']['smtp_port']
        )

        self.logger.info("Report scheduler initialized successfully")

    def load_config(self):
        """Load configuration from file or create default"""

        default_config = {
            "output_directory": "../reports",
            "schedules": {
                "daily_report": {"time": "09:00", "enabled": True},
                "weekly_report": {"day": "monday", "time": "08:00", "enabled": True},
                "monthly_report": {"day": 1, "time": "07:00", "enabled": True},
                "alert_check": {"interval_minutes": 60, "enabled": True}
            },
            "email": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "",
                "sender_password": "",
                "recipients": []
            },
            "alerts": {
                "high_risk_threshold": 15,
                "retention_rate_threshold": 0.6,
                "revenue_risk_threshold": 30000
            },
            "report_retention_days": 90
        }

        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)

            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
            else:
                self.config = default_config
                with open(self.config_file, 'w') as f:
                    json.dump(default_config, f, indent=2)

        except Exception as e:
            self.config = default_config
            print(f"Warning: Could not load config file, using defaults: {e}")

    def setup_logging(self):
        """Setup logging for scheduler"""

        log_dir = os.path.dirname(self.config.get('log_file', '../logs/scheduler.log'))
        os.makedirs(log_dir, exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('../logs/scheduler.log'),
                logging.StreamHandler()
            ]
        )

        self.logger = logging.getLogger('ReportScheduler')

    def schedule_daily_report(self):
        """Schedule daily report generation"""
        if not self.config['schedules']['daily_report']['enabled']:
            return

        report_time = self.config['schedules']['daily_report']['time']

        def daily_job():
            try:
                self.logger.info("Starting daily report generation...")
                filepath, metrics = self.report_gen.generate_daily_report()

                # Send email if configured and alerts exist
                if (self.config['email']['enabled'] and 
                    metrics['high_risk_customers'] > self.config['alerts']['high_risk_threshold']):

                    self.send_daily_report_email(filepath, metrics)

                self.logger.info(f"Daily report completed: {filepath}")

            except Exception as e:
                self.logger.error(f"Daily report generation failed: {e}")

        schedule.every().day.at(report_time).do(daily_job)
        self.logger.info(f"Daily report scheduled for {report_time}")

    def schedule_weekly_report(self):
        """Schedule weekly report generation"""
        if not self.config['schedules']['weekly_report']['enabled']:
            return

        report_day = self.config['schedules']['weekly_report']['day']
        report_time = self.config['schedules']['weekly_report']['time']

        def weekly_job():
            try:
                self.logger.info("Starting weekly report generation...")
                filepath, metrics = self.report_gen.generate_weekly_report()

                # Send weekly summary email
                if self.config['email']['enabled']:
                    self.send_weekly_report_email(filepath, metrics)

                self.logger.info(f"Weekly report completed: {filepath}")

            except Exception as e:
                self.logger.error(f"Weekly report generation failed: {e}")

        getattr(schedule.every(), report_day.lower()).at(report_time).do(weekly_job)
        self.logger.info(f"Weekly report scheduled for {report_day} at {report_time}")

    def schedule_monthly_report(self):
        """Schedule monthly executive report"""
        if not self.config['schedules']['monthly_report']['enabled']:
            return

        def monthly_job():
            try:
                self.logger.info("Starting monthly executive report generation...")
                filepath, data = self.report_gen.generate_executive_summary()

                # Always send monthly executive summary
                if self.config['email']['enabled']:
                    self.send_executive_summary_email(filepath, data)

                self.logger.info(f"Monthly report completed: {filepath}")

            except Exception as e:
                self.logger.error(f"Monthly report generation failed: {e}")

        # Schedule for first day of each month
        schedule.every().month.do(monthly_job)
        self.logger.info("Monthly executive report scheduled")

    def schedule_alert_checks(self):
        """Schedule periodic alert checks"""
        if not self.config['schedules']['alert_check']['enabled']:
            return

        interval = self.config['schedules']['alert_check']['interval_minutes']

        def alert_job():
            try:
                filepath, alert_data = self.report_gen.generate_alert_report()

                # Send email for critical alerts
                if (self.config['email']['enabled'] and 
                    alert_data['critical_alerts'] > 0):

                    self.send_alert_email(alert_data)

                if alert_data['total_alerts'] > 0:
                    self.logger.warning(f"Alerts generated: {alert_data['total_alerts']} total, {alert_data['critical_alerts']} critical")

            except Exception as e:
                self.logger.error(f"Alert check failed: {e}")

        schedule.every(interval).minutes.do(alert_job)
        self.logger.info(f"Alert checks scheduled every {interval} minutes")

    def send_daily_report_email(self, report_filepath, metrics):
        """Send daily report via email"""

        subject = f"Daily Churn Report - {metrics['date']} - {metrics['high_risk_customers']} High Risk"

        body = f"""
        <h2>Daily Churn Report Summary</h2>

        <h3>Key Metrics for {metrics['date']}</h3>
        <ul>
            <li><strong>Total Predictions:</strong> {metrics['total_predictions']}</li>
            <li><strong>High Risk Customers:</strong> {metrics['high_risk_customers']}</li>
            <li><strong>Interventions Made:</strong> {metrics['interventions_made']}</li>
            <li><strong>Successful Retentions:</strong> {metrics['successful_retentions']}</li>
            <li><strong>Retention Rate:</strong> {metrics['retention_rate']:.1%}</li>
            <li><strong>Revenue Saved:</strong> ${metrics['revenue_saved']:,.0f}</li>
        </ul>

        <h3>Changes from Yesterday</h3>
        <ul>
            <li><strong>Predictions:</strong> {metrics['change_from_yesterday']['predictions']:+d}</li>
            <li><strong>High Risk:</strong> {metrics['change_from_yesterday']['high_risk']:+d}</li>
            <li><strong>Retention Rate:</strong> {metrics['change_from_yesterday']['retention_rate']:+.1%}</li>
        </ul>

        <p>Full report is attached. Please review the dashboard for detailed analytics.</p>

        <p>--<br>Automated Churn Prediction System</p>
        """

        return self.send_email_with_attachment(
            subject=subject,
            body=body,
            attachment_path=report_filepath
        )

    def send_weekly_report_email(self, report_filepath, metrics):
        """Send weekly summary email"""

        subject = f"Weekly Churn Summary - Week Ending {metrics['week_ending']}"

        body = f"""
        <h2>Weekly Churn Analysis Summary</h2>

        <h3>Week Ending {metrics['week_ending']}</h3>

        <h3>Weekly Totals</h3>
        <ul>
            <li><strong>Total Predictions:</strong> {metrics['total_predictions']:,}</li>
            <li><strong>Average Daily Predictions:</strong> {metrics['avg_daily_predictions']:.0f}</li>
            <li><strong>High Risk Customers:</strong> {metrics['total_high_risk']}</li>
            <li><strong>Total Interventions:</strong> {metrics['total_interventions']}</li>
            <li><strong>Successful Retentions:</strong> {metrics['total_retentions']}</li>
            <li><strong>Average Retention Rate:</strong> {metrics['avg_retention_rate']:.1%}</li>
            <li><strong>Total Revenue Saved:</strong> ${metrics['total_revenue_saved']:,.0f}</li>
        </ul>

        <h3>Trends</h3>
        <ul>
            <li><strong>Prediction Volume:</strong> {metrics['trend_analysis']['predictions_trend']}</li>
            <li><strong>Risk Level:</strong> {metrics['trend_analysis']['risk_trend']}</li>
        </ul>

        <p>Detailed charts and analysis are attached.</p>

        <p>--<br>Automated Churn Prediction System</p>
        """

        return self.send_email_with_attachment(
            subject=subject,
            body=body,
            attachment_path=report_filepath
        )

    def send_alert_email(self, alert_data):
        """Send critical alert email"""

        subject = f"🚨 CRITICAL CHURN ALERTS - {alert_data['critical_alerts']} Issues Detected"

        critical_alerts = [a for a in alert_data['alerts'] if a['severity'] == 'CRITICAL']

        body = f"""
        <h2 style="color: #e74c3c;">🚨 CRITICAL CHURN SYSTEM ALERTS</h2>

        <p><strong>Alert Time:</strong> {alert_data['timestamp']}</p>
        <p><strong>System Status:</strong> <span style="color: #e74c3c;">{alert_data['system_status']}</span></p>
        <p><strong>Critical Alerts:</strong> {alert_data['critical_alerts']}</p>
        <p><strong>Total Alerts:</strong> {alert_data['total_alerts']}</p>

        <h3>Critical Issues Requiring Immediate Action:</h3>
        <ul style="color: #e74c3c;">
        """

        for alert in critical_alerts:
            body += f"""
            <li>
                <strong>{alert['type']}:</strong> {alert['message']}<br>
                <em>Action Required:</em> {alert['action_required']}
            </li>
            """

        body += """
        </ul>

        <h3>Immediate Actions:</h3>
        <ol>
            <li>Review high-risk customer list in dashboard</li>
            <li>Initiate emergency retention protocols</li>
            <li>Schedule urgent team meeting if multiple critical alerts</li>
            <li>Escalate to management for resource allocation decisions</li>
        </ol>

        <p><strong style="color: #e74c3c;">This is an automated critical alert. Please take immediate action.</strong></p>

        <p>--<br>Automated Churn Prediction System</p>
        """

        return self.send_email(subject=subject, body=body)

    def send_email_with_attachment(self, subject, body, attachment_path=None):
        """Send email with optional attachment"""

        if not self.config['email']['enabled']:
            self.logger.warning("Email not configured, skipping email send")
            return False

        try:
            msg = MIMEMultipart()
            msg['From'] = self.config['email']['sender_email']
            msg['To'] = ', '.join(self.config['email']['recipients'])
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'html'))

            # Add attachment if provided
            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())

                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {os.path.basename(attachment_path)}'
                )
                msg.attach(part)

            # Send email
            server = smtplib.SMTP(self.config['email']['smtp_server'], self.config['email']['smtp_port'])
            server.starttls()
            server.login(self.config['email']['sender_email'], self.config['email']['sender_password'])

            text = msg.as_string()
            server.sendmail(self.config['email']['sender_email'], self.config['email']['recipients'], text)
            server.quit()

            self.logger.info(f"Email sent successfully: {subject}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False

    def send_email(self, subject, body):
        """Send simple email without attachment"""
        return self.send_email_with_attachment(subject, body)

    def start_scheduler(self):
        """Start the report scheduler"""

        self.logger.info("Starting report scheduler...")

        # Setup all schedules
        self.schedule_daily_report()
        self.schedule_weekly_report()
        self.schedule_monthly_report()
        self.schedule_alert_checks()

        self.logger.info("All schedules configured. Starting scheduler loop...")

        # Run scheduler
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute

        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler error: {e}")

    def run_manual_reports(self):
        """Run all reports manually for testing"""

        self.logger.info("Running manual report generation for testing...")

        try:
            # Generate all reports
            daily_path, daily_metrics = self.report_gen.generate_daily_report()
            self.logger.info(f"Daily report: {daily_path}")

            weekly_path, weekly_metrics = self.report_gen.generate_weekly_report()
            self.logger.info(f"Weekly report: {weekly_path}")

            exec_path, exec_data = self.report_gen.generate_executive_summary()
            self.logger.info(f"Executive summary: {exec_path}")

            alert_path, alert_data = self.report_gen.generate_alert_report()
            self.logger.info(f"Alert report: {alert_path}")

            self.logger.info("All manual reports generated successfully")

            return {
                'daily': daily_path,
                'weekly': weekly_path,
                'executive': exec_path,
                'alerts': alert_path
            }

        except Exception as e:
            self.logger.error(f"Manual report generation failed: {e}")
            return None

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Churn Report Scheduler')
    parser.add_argument('--mode', choices=['schedule', 'manual'], default='manual',
                       help='Run in scheduler mode or generate manual reports')
    parser.add_argument('--config', default='../config/report_config.json',
                       help='Path to configuration file')

    args = parser.parse_args()

    # Initialize scheduler
    scheduler = ReportScheduler(config_file=args.config)

    if args.mode == 'schedule':
        scheduler.start_scheduler()
    else:
        results = scheduler.run_manual_reports()
        if results:
            print("\n📊 Manual Reports Generated:")
            for report_type, path in results.items():
                print(f"  • {report_type.title()}: {path}")
        else:
            print("❌ Manual report generation failed")
