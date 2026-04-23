
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import json
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import base64
from io import BytesIO
import schedule
import time
import logging

class ChurnReportGenerator:
    """
    Automated churn prediction report generation system
    """

    def __init__(self, data_source=None, output_dir='../reports'):
        self.data_source = data_source
        self.output_dir = output_dir
        self.setup_logging()

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Report templates
        self.templates = {
            'daily': self.generate_daily_report,
            'weekly': self.generate_weekly_report,
            'monthly': self.generate_monthly_report,
            'executive': self.generate_executive_summary,
            'alert': self.generate_alert_report
        }

    def setup_logging(self):
        """Setup logging for report generation"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('../logs/report_generation.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def load_sample_data(self):
        """Load or generate sample data for reporting"""
        np.random.seed(42)

        # Generate sample prediction data for last 30 days
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')

        daily_data = []
        for date in dates:
            daily_predictions = np.random.poisson(45)
            high_risk_count = np.random.poisson(12)
            interventions = np.random.poisson(8)
            successful_retentions = np.random.poisson(6)

            daily_data.append({
                'date': date,
                'total_predictions': daily_predictions,
                'high_risk_customers': high_risk_count,
                'medium_risk_customers': np.random.poisson(15),
                'low_risk_customers': daily_predictions - high_risk_count - 15,
                'interventions_made': interventions,
                'successful_retentions': successful_retentions,
                'retention_rate': successful_retentions / max(interventions, 1),
                'avg_churn_probability': np.random.uniform(0.25, 0.45),
                'revenue_at_risk': np.random.uniform(15000, 35000),
                'revenue_saved': successful_retentions * np.random.uniform(800, 1500)
            })

        return pd.DataFrame(daily_data)

    def generate_daily_report(self):
        """Generate daily operational report"""
        self.logger.info("Generating daily report...")

        # Load data
        df = self.load_sample_data()
        today_data = df.iloc[-1]
        yesterday_data = df.iloc[-2]

        # Calculate metrics
        metrics = {
            'date': today_data['date'].strftime('%Y-%m-%d'),
            'total_predictions': int(today_data['total_predictions']),
            'high_risk_customers': int(today_data['high_risk_customers']),
            'interventions_made': int(today_data['interventions_made']),
            'successful_retentions': int(today_data['successful_retentions']),
            'retention_rate': today_data['retention_rate'],
            'revenue_saved': today_data['revenue_saved'],
            'avg_churn_probability': today_data['avg_churn_probability'],
            'change_from_yesterday': {
                'predictions': int(today_data['total_predictions'] - yesterday_data['total_predictions']),
                'high_risk': int(today_data['high_risk_customers'] - yesterday_data['high_risk_customers']),
                'retention_rate': today_data['retention_rate'] - yesterday_data['retention_rate']
            }
        }

        # Generate HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Daily Churn Report - {metrics['date']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                .container {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 20px; }}
                .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px 0; }}
                .metric-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }}
                .metric-card h3 {{ margin: 0 0 10px 0; font-size: 14px; opacity: 0.9; }}
                .metric-card .value {{ font-size: 28px; font-weight: bold; margin: 10px 0; }}
                .metric-card .change {{ font-size: 12px; opacity: 0.8; }}
                .alert {{ background: #e74c3c; color: white; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .success {{ background: #27ae60; color: white; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .warning {{ background: #f39c12; color: white; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .footer {{ text-align: center; margin-top: 30px; color: #7f8c8d; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔮 Daily Churn Prediction Report</h1>
                    <h2>{metrics['date']}</h2>
                </div>

                <div class="metric-grid">
                    <div class="metric-card">
                        <h3>📊 Total Predictions</h3>
                        <div class="value">{metrics['total_predictions']}</div>
                        <div class="change">{metrics['change_from_yesterday']['predictions']:+d} from yesterday</div>
                    </div>
                    <div class="metric-card">
                        <h3>🚨 High Risk Customers</h3>
                        <div class="value">{metrics['high_risk_customers']}</div>
                        <div class="change">{metrics['change_from_yesterday']['high_risk']:+d} from yesterday</div>
                    </div>
                    <div class="metric-card">
                        <h3>🎯 Interventions Made</h3>
                        <div class="value">{metrics['interventions_made']}</div>
                    </div>
                    <div class="metric-card">
                        <h3>✅ Successful Retentions</h3>
                        <div class="value">{metrics['successful_retentions']}</div>
                    </div>
                    <div class="metric-card">
                        <h3>📈 Retention Rate</h3>
                        <div class="value">{metrics['retention_rate']:.1%}</div>
                        <div class="change">{metrics['change_from_yesterday']['retention_rate']:+.1%} from yesterday</div>
                    </div>
                    <div class="metric-card">
                        <h3>💰 Revenue Saved</h3>
                        <div class="value">${metrics['revenue_saved']:,.0f}</div>
                    </div>
                </div>

                <div class="alerts">
        """

        # Add alerts based on metrics
        if metrics['high_risk_customers'] > 15:
            html_content += f"""
                    <div class="alert">
                        🚨 <strong>High Alert:</strong> {metrics['high_risk_customers']} high-risk customers detected today. Immediate action recommended.
                    </div>
            """

        if metrics['retention_rate'] > 0.75:
            html_content += f"""
                    <div class="success">
                        ✅ <strong>Excellent Performance:</strong> {metrics['retention_rate']:.1%} retention rate achieved today!
                    </div>
            """
        elif metrics['retention_rate'] < 0.5:
            html_content += f"""
                    <div class="warning">
                        ⚠️ <strong>Attention Needed:</strong> Retention rate of {metrics['retention_rate']:.1%} is below target.
                    </div>
            """

        html_content += f"""
                </div>

                <div class="footer">
                    <p>Generated automatically by Churn Prediction System | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
            </div>
        </body>
        </html>
        """

        # Save report
        filename = f"daily_report_{metrics['date']}.html"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        self.logger.info(f"Daily report saved to {filepath}")
        return filepath, metrics

    def generate_weekly_report(self):
        """Generate weekly summary report"""
        self.logger.info("Generating weekly report...")

        df = self.load_sample_data()
        week_data = df.tail(7)

        # Weekly aggregates
        weekly_metrics = {
            'week_ending': datetime.now().strftime('%Y-%m-%d'),
            'total_predictions': int(week_data['total_predictions'].sum()),
            'avg_daily_predictions': week_data['total_predictions'].mean(),
            'total_high_risk': int(week_data['high_risk_customers'].sum()),
            'total_interventions': int(week_data['interventions_made'].sum()),
            'total_retentions': int(week_data['successful_retentions'].sum()),
            'avg_retention_rate': week_data['retention_rate'].mean(),
            'total_revenue_saved': week_data['revenue_saved'].sum(),
            'avg_churn_probability': week_data['avg_churn_probability'].mean(),
            'trend_analysis': {
                'predictions_trend': 'increasing' if week_data['total_predictions'].iloc[-1] > week_data['total_predictions'].iloc[0] else 'decreasing',
                'risk_trend': 'increasing' if week_data['high_risk_customers'].iloc[-1] > week_data['high_risk_customers'].iloc[0] else 'decreasing'
            }
        }

        # Create visualizations
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle(f'Weekly Churn Analysis - Week Ending {weekly_metrics["week_ending"]}', fontsize=16)

        # Daily predictions trend
        axes[0,0].plot(week_data['date'], week_data['total_predictions'], marker='o', color='#3498db')
        axes[0,0].set_title('Daily Predictions')
        axes[0,0].tick_params(axis='x', rotation=45)

        # Risk distribution
        risk_data = [
            week_data['high_risk_customers'].sum(),
            week_data['medium_risk_customers'].sum(), 
            week_data['low_risk_customers'].sum()
        ]
        axes[0,1].pie(risk_data, labels=['High Risk', 'Medium Risk', 'Low Risk'], 
                     colors=['#e74c3c', '#f39c12', '#27ae60'], autopct='%1.1f%%')
        axes[0,1].set_title('Risk Distribution')

        # Retention performance
        axes[1,0].bar(week_data['date'], week_data['retention_rate'], color='#2ecc71')
        axes[1,0].set_title('Daily Retention Rate')
        axes[1,0].tick_params(axis='x', rotation=45)
        axes[1,0].axhline(y=0.6, color='red', linestyle='--', label='Target')
        axes[1,0].legend()

        # Revenue impact
        axes[1,1].bar(week_data['date'], week_data['revenue_saved'], color='#9b59b6')
        axes[1,1].set_title('Daily Revenue Saved')
        axes[1,1].tick_params(axis='x', rotation=45)

        plt.tight_layout()

        # Save chart
        chart_filename = f"weekly_charts_{weekly_metrics['week_ending']}.png"
        chart_filepath = os.path.join(self.output_dir, chart_filename)
        plt.savefig(chart_filepath, dpi=300, bbox_inches='tight')
        plt.close()

        # Generate JSON summary
        json_filename = f"weekly_summary_{weekly_metrics['week_ending']}.json"
        json_filepath = os.path.join(self.output_dir, json_filename)

        with open(json_filepath, 'w') as f:
            json.dump(weekly_metrics, f, indent=2, default=str)

        self.logger.info(f"Weekly report saved to {json_filepath}")
        return json_filepath, weekly_metrics

    def generate_executive_summary(self):
        """Generate executive summary report"""
        self.logger.info("Generating executive summary...")

        df = self.load_sample_data()

        # Executive metrics
        executive_data = {
            'report_date': datetime.now().strftime('%Y-%m-%d'),
            'period': '30 days',
            'key_metrics': {
                'total_customers_analyzed': int(df['total_predictions'].sum()),
                'high_risk_customers': int(df['high_risk_customers'].sum()),
                'successful_interventions': int(df['successful_retentions'].sum()),
                'revenue_protected': df['revenue_saved'].sum(),
                'avg_retention_rate': df['retention_rate'].mean(),
                'model_accuracy': 0.842,  # From model performance
                'roi_intervention_program': 3.2  # Calculated ROI
            },
            'recommendations': [
                "Increase intervention budget by 25% to capture more at-risk revenue",
                "Implement automated alerts for customers with >80% churn probability",
                "Focus retention efforts on high-CLV customers in month-to-month contracts",
                "Develop specialized retention programs for fiber optic customers"
            ],
            'next_actions': [
                "Deploy enhanced model version 2.1 with improved accuracy",
                "Integrate real-time alerting system",
                "Establish weekly executive review meetings",
                "Create customer success team KPIs based on retention metrics"
            ]
        }

        # Save executive summary
        exec_filename = f"executive_summary_{executive_data['report_date']}.json"
        exec_filepath = os.path.join(self.output_dir, exec_filename)

        with open(exec_filepath, 'w') as f:
            json.dump(executive_data, f, indent=2)

        self.logger.info(f"Executive summary saved to {exec_filepath}")
        return exec_filepath, executive_data

    def generate_alert_report(self, alert_conditions=None):
        """Generate alert-based report for immediate attention items"""
        self.logger.info("Generating alert report...")

        df = self.load_sample_data()
        latest_data = df.iloc[-1]

        alerts = []

        # Check for high-risk spike
        if latest_data['high_risk_customers'] > 15:
            alerts.append({
                'type': 'HIGH_RISK_SPIKE',
                'severity': 'CRITICAL',
                'message': f"High-risk customer count: {latest_data['high_risk_customers']} (threshold: 15)",
                'action_required': 'Immediate review and intervention planning required'
            })

        # Check for low retention rate
        if latest_data['retention_rate'] < 0.5:
            alerts.append({
                'type': 'LOW_RETENTION',
                'severity': 'HIGH',
                'message': f"Retention rate: {latest_data['retention_rate']:.1%} (target: >60%)",
                'action_required': 'Review intervention strategies and customer success processes'
            })

        # Check for revenue at risk
        if latest_data['revenue_at_risk'] > 30000:
            alerts.append({
                'type': 'HIGH_REVENUE_RISK',
                'severity': 'HIGH',
                'message': f"Revenue at risk: ${latest_data['revenue_at_risk']:,.0f} (threshold: $30,000)",
                'action_required': 'Prioritize high-value customer retention efforts'
            })

        alert_report = {
            'timestamp': datetime.now().isoformat(),
            'total_alerts': len(alerts),
            'critical_alerts': len([a for a in alerts if a['severity'] == 'CRITICAL']),
            'alerts': alerts,
            'system_status': 'OPERATIONAL' if len(alerts) == 0 else 'ATTENTION_REQUIRED'
        }

        # Save alert report
        alert_filename = f"alert_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        alert_filepath = os.path.join(self.output_dir, alert_filename)

        with open(alert_filepath, 'w') as f:
            json.dump(alert_report, f, indent=2)

        self.logger.info(f"Alert report saved to {alert_filepath}")
        return alert_filepath, alert_report

    def schedule_reports(self):
        """Schedule automated report generation"""
        self.logger.info("Setting up automated report scheduling...")

        # Schedule daily reports at 9 AM
        schedule.every().day.at("09:00").do(self.generate_daily_report)

        # Schedule weekly reports on Mondays at 8 AM
        schedule.every().monday.at("08:00").do(self.generate_weekly_report)

        # Schedule monthly executive summary on 1st of month at 7 AM
        schedule.every().month.do(self.generate_executive_summary)

        # Check for alerts every hour
        schedule.every().hour.do(self.generate_alert_report)

        self.logger.info("Report scheduling configured successfully")

        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

# Email notification system
class EmailReporter:
    """Email notification system for critical alerts"""

    def __init__(self, smtp_server="smtp.gmail.com", smtp_port=587):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port

    def send_alert_email(self, alert_data, recipients, sender_email, sender_password):
        """Send email alert for critical issues"""

        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = f"🚨 Churn Alert: {alert_data['total_alerts']} Critical Issues"

        # Email body
        body = f"""
        <html>
        <body>
            <h2>Customer Churn Alert Report</h2>
            <p><strong>Timestamp:</strong> {alert_data['timestamp']}</p>
            <p><strong>System Status:</strong> {alert_data['system_status']}</p>
            <p><strong>Total Alerts:</strong> {alert_data['total_alerts']}</p>

            <h3>Critical Issues:</h3>
            <ul>
        """

        for alert in alert_data['alerts']:
            if alert['severity'] == 'CRITICAL':
                body += f"<li><strong>{alert['type']}:</strong> {alert['message']}</li>"

        body += """
            </ul>

            <p><strong>Immediate action required.</strong> Please review the full report in the dashboard.</p>

            <p>--<br>
            Automated Churn Prediction System</p>
        </body>
        </html>
        """

        msg.attach(MIMEText(body, 'html'))

        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            text = msg.as_string()
            server.sendmail(sender_email, recipients, text)
            server.quit()

            logging.info(f"Alert email sent to {recipients}")
            return True

        except Exception as e:
            logging.error(f"Failed to send alert email: {e}")
            return False

if __name__ == "__main__":
    # Initialize report generator
    report_gen = ChurnReportGenerator()

    # Generate sample reports
    daily_report, daily_metrics = report_gen.generate_daily_report()
    weekly_report, weekly_metrics = report_gen.generate_weekly_report()
    exec_report, exec_data = report_gen.generate_executive_summary()
    alert_report, alert_data = report_gen.generate_alert_report()

    print("Sample reports generated successfully!")

    # Optionally start scheduler (commented out for demo)
    # report_gen.schedule_reports()
