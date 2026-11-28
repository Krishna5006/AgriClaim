"""PDF report generation for PMFBY crop loss claims."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
from typing import List, Optional
import os
import logging

logger = logging.getLogger(__name__)


class PMFBYReportGenerator:
    """Generate PDF reports for PMFBY crop loss claims."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup custom styles for the report."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1a5f3a'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='Subtitle',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.grey,
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#1a5f3a'),
            spaceAfter=6,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Field label style
        self.styles.add(ParagraphStyle(
            name='FieldLabel',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.grey,
            fontName='Helvetica-Bold'
        ))
        
        # Field value style
        self.styles.add(ParagraphStyle(
            name='FieldValue',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            fontName='Helvetica',
            spaceAfter=8
        ))
        
        # Disclaimer style
        self.styles.add(ParagraphStyle(
            name='Disclaimer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_JUSTIFY,
            fontName='Helvetica-Oblique'
        ))
    
    def generate_report(
        self,
        incident: dict,
        evidence: List[dict],
        weather: Optional[dict],
        output_path: str
    ) -> str:
        """
        Generate a complete PMFBY claim report.
        
        Args:
            incident: Incident details dictionary
            evidence: List of evidence items
            weather: Weather data dictionary (optional)
            output_path: Path where PDF should be saved
            
        Returns:
            Path to generated PDF file
        """
        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Header
        story.append(Paragraph("PMFBY CROP LOSS CLAIM", self.styles['CustomTitle']))
        story.append(Paragraph(
            "Pradhan Mantri Fasal Bima Yojana",
            self.styles['Subtitle']
        ))
        story.append(Spacer(1, 0.2*inch))
        
        # Report metadata
        story.append(Paragraph(f"Report Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", self.styles['Normal']))
        story.append(Paragraph(f"Claim ID: AGRI-{incident.get('id', 'N/A')}", self.styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Section 1: Farmer Information
        story.append(Paragraph("1. FARMER INFORMATION", self.styles['SectionHeader']))
        farmer_data = [
            ['Name:', incident.get('farmer_name', 'Not provided')],
            ['Phone:', incident.get('farmer_phone', 'Not provided')],
            ['Village/Location:', incident.get('location_name', 'Not provided')],
            ['Survey Number:', incident.get('survey_number', 'Not provided')],
        ]
        farmer_table = Table(farmer_data, colWidths=[1.5*inch, 4*inch])
        farmer_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(farmer_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Section 2: Crop and Incident Details
        story.append(Paragraph("2. CROP AND INCIDENT DETAILS", self.styles['SectionHeader']))
        incident_data = [
            ['Crop Type:', incident.get('crop_type', 'Not specified')],
            ['Crop Variety:', incident.get('crop_variety', 'Not specified')],
            ['Sowing Date:', self._format_date(incident.get('sowing_date'))],
            ['Area (acres):', str(incident.get('area_acres', 'Not specified'))],
            ['Incident Type:', incident.get('incident_type', 'Not specified')],
            ['Incident Date:', self._format_date(incident.get('incident_date'))],
            ['Estimated Loss (%):', str(incident.get('estimated_loss_percentage', 'Not assessed'))],
        ]
        incident_table = Table(incident_data, colWidths=[1.5*inch, 4*inch])
        incident_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(incident_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Section 3: Damage Description
        story.append(Paragraph("3. DAMAGE DESCRIPTION", self.styles['SectionHeader']))
        damage_desc = incident.get('damage_description', 'No description provided')
        story.append(Paragraph(damage_desc, self.styles['FieldValue']))
        story.append(Spacer(1, 0.2*inch))
        
        # Section 4: Location
        story.append(Paragraph("4. LOCATION COORDINATES", self.styles['SectionHeader']))
        lat = incident.get('latitude')
        lon = incident.get('longitude')
        if lat and lon:
            location_data = [
                ['Latitude:', f"{lat:.6f}"],
                ['Longitude:', f"{lon:.6f}"],
                ['GPS Accuracy:', f"{incident.get('gps_accuracy_meters', 'N/A')} meters" if incident.get('gps_accuracy_meters') else 'N/A'],
            ]
            location_table = Table(location_data, colWidths=[1.5*inch, 4*inch])
            location_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(location_table)
            
            # Google Maps link
            maps_url = f"https://www.google.com/maps?q={lat},{lon}"
            story.append(Paragraph(
                f'<link href="{maps_url}" color="blue">View on Google Maps</link>',
                self.styles['Normal']
            ))
        else:
            story.append(Paragraph("Location coordinates not available", self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Section 5: Weather Data
        story.append(Paragraph("5. WEATHER DATA", self.styles['SectionHeader']))
        if weather:
            weather_status = weather.get('data_status', 'unknown')
            if weather_status == 'available':
                weather_data = [
                    ['Date:', self._format_date(weather.get('observation_date'))],
                    ['Rainfall:', f"{weather.get('rainfall_mm', 0):.1f} mm"],
                    ['Wind Speed:', f"{weather.get('wind_speed_kmh', 0):.1f} km/h"],
                    ['Temperature (Max):', f"{weather.get('temperature_max_c', 0):.1f}°C"],
                    ['Temperature (Min):', f"{weather.get('temperature_min_c', 0):.1f}°C"],
                    ['Temperature (Mean):', f"{weather.get('temperature_mean_c', 0):.1f}°C"],
                    ['Data Source:', weather.get('provider', 'Unknown')],
                ]
                weather_table = Table(weather_data, colWidths=[1.5*inch, 4*inch])
                weather_table.setStyle(TableStyle([
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ]))
                story.append(weather_table)
            else:
                story.append(Paragraph(
                    f"Weather data status: {weather_status}",
                    self.styles['Normal']
                ))
        else:
            story.append(Paragraph("Weather data not available", self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Section 6: Evidence Summary
        story.append(Paragraph("6. EVIDENCE SUMMARY", self.styles['SectionHeader']))
        photo_count = len([e for e in evidence if e.get('evidence_type') == 'photo'])
        video_count = len([e for e in evidence if e.get('evidence_type') == 'video'])
        doc_count = len([e for e in evidence if e.get('evidence_type') == 'document'])
        
        evidence_data = [
            ['Photos:', str(photo_count)],
            ['Videos:', str(video_count)],
            ['Documents:', str(doc_count)],
            ['Total Evidence Items:', str(len(evidence))],
        ]
        evidence_table = Table(evidence_data, colWidths=[1.5*inch, 4*inch])
        evidence_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(evidence_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Evidence details with thumbnails
        if evidence:
            story.append(Paragraph("Evidence Items:", self.styles['FieldLabel']))
            for i, item in enumerate(evidence, 1):
                evidence_line = f"{i}. {item.get('evidence_type', 'Unknown').title()}"
                if item.get('description'):
                    evidence_line += f" - {item['description']}"
                story.append(Paragraph(evidence_line, self.styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Disclaimer
        story.append(Paragraph("IMPORTANT DISCLAIMER", self.styles['SectionHeader']))
        disclaimer_text = """
        This report is generated by AgriClaim assistant application and is intended to help farmers 
        prepare documentation for PMFBY crop insurance claims. This is NOT an official claim form. 
        You must submit your claim through official channels:<br/>
        <br/>
        1. Contact your insurance company directly<br/>
        2. Report to your local agriculture office<br/>
        3. Call PMFBY helpline: 1800-180-1551<br/>
        <br/>
        Weather data is sourced from public APIs and may not match official records. 
        GPS coordinates are captured from your device and should be verified. 
        All information in this report should be verified before official submission.
        """
        story.append(Paragraph(disclaimer_text, self.styles['Disclaimer']))
        
        # Build PDF
        try:
            doc.build(story)
            logger.info(f"Report generated successfully: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise
    
    def _format_date(self, date_value) -> str:
        """Format date for display."""
        if not date_value:
            return "Not specified"
        
        if isinstance(date_value, str):
            try:
                date_value = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
            except:
                return date_value
        
        if isinstance(date_value, datetime):
            return date_value.strftime("%d %B %Y")
        
        return str(date_value)
