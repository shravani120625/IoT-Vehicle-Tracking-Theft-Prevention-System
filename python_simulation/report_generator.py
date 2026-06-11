import pandas as pd
import os
import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Custom canvas to enable 2-pass page numbering ('Page X of Y')
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (Top of every page)
        self.drawString(54, 750, "IoT Vehicle Tracking & Theft Prevention System - Telematics Report")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 742, letter[0] - 54, 742)
        
        # Footer (Bottom of every page)
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 40, page_text)
        self.drawString(54, 40, f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.line(54, 52, letter[0] - 54, 52)
        
        self.restoreState()

def generate_pdf_report(csv_path="outputs/location_log.csv", pdf_path="outputs/vehicle_report.pdf"):
    """
    Reads the telemetry log CSV and compiles a styled PDF report.
    """
    if not os.path.exists(csv_path):
        print(f"[ERROR] Cannot generate report: CSV file '{csv_path}' not found.")
        return False
        
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    # Load Telemetry data
    df = pd.read_csv(csv_path)
    
    # Calculate Summary Statistics
    total_records = len(df)
    theft_records = df[df["status"] == "THEFT DETECTED"]
    theft_count = len(theft_records)
    geofence_breach_count = len(df[df["status"] == "GEOFENCE BREACH"])
    
    max_speed = df["speed"].max()
    avg_speed = df["speed"].mean()
    
    latest_record = df.iloc[-1]
    final_status = latest_record["status"]
    
    # Document Setup
    # Letter size: 612 x 792 points. Top margin 70pt to avoid header overlap, bottom margin 70pt.
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=75,
        bottomMargin=75
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=15
    )
    
    section_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#334155")
    )
    
    cell_style = ParagraphStyle(
        'CellText',
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1E293B")
    )
    
    cell_header_style = ParagraphStyle(
        'CellHeader',
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white
    )

    story = []
    
    # 1. Document Title
    story.append(Paragraph("Vehicle Security Telematics Report", title_style))
    story.append(Paragraph(f"<b>System:</b> IoT Fleet Guard v1.0 | <b>Asset ID:</b> MH-14-TH-9904", body_style))
    story.append(Spacer(1, 15))
    
    # 2. Executive Summary Box (Table)
    summary_data = [
        [
            Paragraph("<b>Total Log Points</b>", body_style), 
            Paragraph(str(total_records), body_style),
            Paragraph("<b>Avg / Max Speed</b>", body_style), 
            Paragraph(f"{avg_speed:.1f} / {max_speed:.1f} km/h", body_style)
        ],
        [
            Paragraph("<b>Theft Alerts</b>", body_style), 
            Paragraph(f"<font color='red'><b>{theft_count}</b></font>" if theft_count > 0 else "0", body_style),
            Paragraph("<b>Geofence Breaches</b>", body_style), 
            Paragraph(f"<font color='orange'><b>{geofence_breach_count}</b></font>" if geofence_breach_count > 0 else "0", body_style)
        ],
        [
            Paragraph("<b>Final Position</b>", body_style),
            Paragraph(f"{latest_record['latitude']:.4f}, {latest_record['longitude']:.4f}", body_style),
            Paragraph("<b>Security Status</b>", body_style),
            Paragraph(f"<font color='red'><b>{final_status}</b></font>" if final_status == "THEFT DETECTED" else f"<font color='green'><b>{final_status}</b></font>", body_style)
        ]
    ]
    
    summary_table = Table(summary_data, colWidths=[110, 140, 110, 144])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 18))
    
    # 3. Telemetry Log Title
    story.append(Paragraph("Detailed Coordinate Log History", section_style))
    
    # 4. Telemetry Log Table
    table_headers = ["Timestamp", "Latitude", "Longitude", "Speed", "Security Status", "Alert Type"]
    table_rows = [[Paragraph(h, cell_header_style) for h in table_headers]]
    
    # Populate table rows
    for index, row in df.iterrows():
        # Determine status text styling and row coloring
        status_val = str(row["status"])
        alert_val = str(row.get("alert_type", "NONE"))
        if pd.isna(row.get("alert_type")):
            # Fallback if alert_type column is missing
            if status_val == "THEFT DETECTED":
                alert_val = "UNAUTHORIZED MOVEMENT"
            elif status_val == "GEOFENCE BREACH":
                alert_val = "OUT OF BOUNDS"
            else:
                alert_val = "NONE"
                
        # Format status cell HTML
        if status_val == "THEFT DETECTED":
            status_html = f"<font color='red'><b>{status_val}</b></font>"
            alert_html = f"<font color='red'><b>{alert_val}</b></font>"
        elif status_val == "GEOFENCE BREACH":
            status_html = f"<font color='orange'><b>{status_val}</b></font>"
            alert_html = f"<font color='orange'><b>{alert_val}</b></font>"
        else:
            status_html = f"<font color='green'>{status_val}</font>"
            alert_html = f"<font color='grey'>{alert_val}</font>"
            
        row_cells = [
            Paragraph(str(row["timestamp"]), cell_style),
            Paragraph(f"{row['latitude']:.5f}", cell_style),
            Paragraph(f"{row['longitude']:.5f}", cell_style),
            Paragraph(f"{row['speed']} km/h", cell_style),
            Paragraph(status_html, cell_style),
            Paragraph(alert_html, cell_style)
        ]
        table_rows.append(row_cells)
        
    # Table Width settings: total 504 points
    telemetry_table = Table(table_rows, colWidths=[104, 70, 70, 60, 100, 100])
    
    # Set base table style
    t_style = [
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('TOPPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('PADDING', (0,1), (-1,-1), 5),
    ]
    
    # Alternate row colors and highlight alerts
    for idx in range(1, len(table_rows)):
        row_status = df.iloc[idx-1]["status"]
        if row_status == "THEFT DETECTED":
            t_style.append(('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#FEE2E2"))) # Light red
        elif row_status == "GEOFENCE BREACH":
            t_style.append(('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#FEF3C7"))) # Light orange
        else:
            if idx % 2 == 0:
                t_style.append(('BACKGROUND', (0, idx), (-1, idx), colors.HexColor("#F8FAFC"))) # Light grey alternate
                
    telemetry_table.setStyle(TableStyle(t_style))
    story.append(telemetry_table)
    
    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] PDF Report generated at: {pdf_path}")
    return True

if __name__ == "__main__":
    # Generate dummy location_log.csv if it doesn't exist to test compile
    os.makedirs("outputs", exist_ok=True)
    if not os.path.exists("outputs/location_log.csv"):
        dummy_df = pd.DataFrame([
            {"timestamp": "2026-06-11 10:00:00", "latitude": 21.1458, "longitude": 79.0882, "speed": 0.0, "status": "SAFE", "alert_type": "NONE"},
            {"timestamp": "2026-06-11 10:01:00", "latitude": 21.1462, "longitude": 79.0885, "speed": 12.0, "status": "SAFE", "alert_type": "NONE"},
            {"timestamp": "2026-06-11 10:02:00", "latitude": 21.1550, "longitude": 79.0990, "speed": 45.0, "status": "GEOFENCE BREACH", "alert_type": "VEHICLE EXITING SAFE ZONE"},
            {"timestamp": "2026-06-11 10:03:00", "latitude": 21.1600, "longitude": 79.1100, "speed": 55.0, "status": "THEFT DETECTED", "alert_type": "UNAUTHORIZED IGNITION"}
        ])
        dummy_df.to_csv("outputs/location_log.csv", index=False)
    
    generate_pdf_report()
