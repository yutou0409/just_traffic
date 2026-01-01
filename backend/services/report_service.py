"""
报告生成服务
"""
import os
import uuid
from datetime import datetime
from django.conf import settings


class ReportService:
    """分析报告生成服务"""
    
    def __init__(self):
        self.output_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate(self, analysis, report):
        """生成分析报告"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = uuid.uuid4().hex[:8]
        
        if report.format == 'pdf':
            return self._generate_pdf(analysis, report, timestamp, unique_id)
        elif report.format == 'docx':
            return self._generate_docx(analysis, report, timestamp, unique_id)
        else:
            return self._generate_html(analysis, report, timestamp, unique_id)
    
    def _generate_pdf(self, analysis, report, timestamp, unique_id):
        """生成PDF报告"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
            from reportlab.lib.styles import getSampleStyleSheet
            
            filename = f"report_{timestamp}_{unique_id}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            styles = getSampleStyleSheet()
            content = []
            
            content.append(Paragraph(report.title, styles['Title']))
            content.append(Spacer(1, 20))
            content.append(Paragraph(f"分析名称: {analysis.name}", styles['Normal']))
            content.append(Paragraph(f"创建时间: {analysis.created_at}", styles['Normal']))
            
            if analysis.results:
                results = analysis.results
                content.append(Spacer(1, 15))
                content.append(Paragraph("统计数据:", styles['Heading2']))
                content.append(Paragraph(f"植被覆盖率: {results.get('vegetation_ratio', 0):.2f}%", styles['Normal']))
            
            doc.build(content)
            return filepath
        except ImportError:
            return self._generate_html(analysis, report, timestamp, unique_id)
    
    def _generate_docx(self, analysis, report, timestamp, unique_id):
        """生成Word报告"""
        try:
            from docx import Document
            
            filename = f"report_{timestamp}_{unique_id}.docx"
            filepath = os.path.join(self.output_dir, filename)
            
            doc = Document()
            doc.add_heading(report.title, 0)
            doc.add_paragraph(f'分析名称: {analysis.name}')
            doc.add_paragraph(f'创建时间: {analysis.created_at}')
            
            if analysis.results:
                doc.add_heading('统计数据', level=1)
                results = analysis.results
                doc.add_paragraph(f'植被覆盖率: {results.get("vegetation_ratio", 0):.2f}%')
            
            doc.save(filepath)
            return filepath
        except ImportError:
            return self._generate_html(analysis, report, timestamp, unique_id)
    
    def _generate_html(self, analysis, report, timestamp, unique_id):
        """生成HTML报告"""
        filename = f"report_{timestamp}_{unique_id}.html"
        filepath = os.path.join(self.output_dir, filename)
        results = analysis.results or {}
        
        html = f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>{report.title}</title>
<style>body{{font-family:Arial;max-width:800px;margin:auto;padding:20px}}
h1{{color:#2E7D32}}table{{width:100%;border-collapse:collapse}}
th,td{{border:1px solid #ddd;padding:10px}}th{{background:#4CAF50;color:white}}</style></head>
<body><h1>{report.title}</h1>
<p><strong>分析名称:</strong> {analysis.name}</p>
<p><strong>创建时间:</strong> {analysis.created_at}</p>
<h2>统计数据</h2>
<table><tr><th>指标</th><th>值</th></tr>
<tr><td>植被覆盖率</td><td>{results.get('vegetation_ratio', 0):.2f}%</td></tr>
<tr><td>高植被</td><td>{results.get('high_vegetation', 0):.2f}%</td></tr>
<tr><td>中植被</td><td>{results.get('medium_vegetation', 0):.2f}%</td></tr>
<tr><td>低植被</td><td>{results.get('low_vegetation', 0):.2f}%</td></tr>
</table>
<p style="text-align:center;color:#666;margin-top:30px">
报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p></body></html>'''
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        return filepath
