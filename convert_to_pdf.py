#!/usr/bin/env python3
"""
Script untuk konversi Markdown ke PDF
Memerlukan: pip install markdown2 pdfkit
"""

import os
import subprocess
import sys

def convert_md_to_pdf():
    """Convert DOKUMENTASI.md to PDF"""

    # Path files
    md_file = r"C:\Users\LENOVO\Documents\tugas_ai\DOKUMENTASI.md"
    html_file = r"C:\Users\LENOVO\Documents\tugas_ai\DOKUMENTASI.html"
    pdf_file = r"C:\Users\LENOVO\Documents\tugas_ai\DOKUMENTASI.pdf"

    # Check if markdown file exists
    if not os.path.exists(md_file):
        print("[ERROR] File tidak ditemukan: " + md_file)
        return False

    try:
        # Step 1: Convert Markdown to HTML
        print("[INFO] Converting Markdown to HTML...")
        with open(md_file, 'r', encoding='utf-8') as f:
            md_content = f.read()

        # Create HTML with CSS styling
        html_content = """<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StuntGuard AI - Dokumentasi</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
            padding: 40px;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        h1 {
            color: #0066FF;
            border-bottom: 3px solid #0066FF;
            padding-bottom: 10px;
            margin-top: 30px;
            margin-bottom: 20px;
            font-size: 2.5em;
        }

        h2 {
            color: #0066FF;
            margin-top: 25px;
            margin-bottom: 15px;
            font-size: 1.8em;
            border-left: 4px solid #0066FF;
            padding-left: 10px;
        }

        h3 {
            color: #00D4FF;
            margin-top: 20px;
            margin-bottom: 10px;
            font-size: 1.3em;
        }

        h4 {
            color: #555;
            margin-top: 15px;
            margin-bottom: 8px;
        }

        p {
            margin-bottom: 15px;
            text-align: justify;
        }

        ul, ol {
            margin-left: 30px;
            margin-bottom: 15px;
        }

        li {
            margin-bottom: 8px;
        }

        code {
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            color: #d63384;
        }

        pre {
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            margin-bottom: 15px;
            border-left: 4px solid #0066FF;
        }

        pre code {
            color: #333;
            padding: 0;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }

        table th {
            background-color: #0066FF;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }

        table td {
            padding: 10px 12px;
            border-bottom: 1px solid #ddd;
        }

        table tr:nth-child(even) {
            background-color: #f9f9f9;
        }

        table tr:hover {
            background-color: #f0f8ff;
        }

        blockquote {
            border-left: 4px solid #0066FF;
            padding-left: 15px;
            margin-left: 0;
            margin-bottom: 15px;
            color: #666;
            font-style: italic;
        }

        .toc {
            background-color: #f0f8ff;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
            border-left: 4px solid #0066FF;
        }

        .toc ul {
            list-style-type: none;
            margin-left: 0;
        }

        .toc li {
            margin-bottom: 5px;
        }

        .toc a {
            color: #0066FF;
            text-decoration: none;
        }

        .toc a:hover {
            text-decoration: underline;
        }

        .highlight {
            background-color: #fff3cd;
            padding: 2px 4px;
            border-radius: 3px;
        }

        .success {
            color: #10B981;
            font-weight: 600;
        }

        .warning {
            color: #F59E0B;
            font-weight: 600;
        }

        .danger {
            color: #EF4444;
            font-weight: 600;
        }

        hr {
            border: none;
            border-top: 2px solid #0066FF;
            margin: 30px 0;
        }

        .page-break {
            page-break-after: always;
        }

        @media print {
            body {
                padding: 0;
            }
            .container {
                box-shadow: none;
                padding: 0;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        """ + convert_markdown_to_html(md_content) + """
    </div>
</body>
</html>"""

        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print("[OK] HTML created: " + html_file)

        # Step 2: Convert HTML to PDF using wkhtmltopdf
        print("[INFO] Converting HTML to PDF...")
        try:
            # Try using wkhtmltopdf if installed
            subprocess.run([
                'wkhtmltopdf',
                '--enable-local-file-access',
                '--margin-top', '15',
                '--margin-bottom', '15',
                '--margin-left', '15',
                '--margin-right', '15',
                html_file,
                pdf_file
            ], check=True)
            print("[OK] PDF created: " + pdf_file)
        except FileNotFoundError:
            print("[WARNING] wkhtmltopdf not found. Trying alternative method...")
            # Alternative: Use pdfkit with weasyprint
            try:
                import pdfkit
                options = {
                    'page-size': 'A4',
                    'margin-top': '0.75in',
                    'margin-right': '0.75in',
                    'margin-bottom': '0.75in',
                    'margin-left': '0.75in',
                    'encoding': "UTF-8",
                    'no-outline': None,
                    'enable-local-file-access': None,
                }
                pdfkit.from_file(html_file, pdf_file, options=options)
                print("[OK] PDF created: " + pdf_file)
            except Exception as e:
                print("[ERROR] pdfkit failed: " + str(e))
                print("[INFO] Install wkhtmltopdf for PDF conversion")
                print("[INFO] Windows: choco install wkhtmltopdf")
                print("[INFO] Or: pip install pdfkit weasyprint")
                return False

        # Clean up HTML file
        if os.path.exists(html_file):
            os.remove(html_file)
            print("[OK] Cleaned up temporary HTML file")

        print("\n[SUCCESS] Konversi selesai!")
        print("[INFO] PDF tersimpan di: " + pdf_file)
        return True

    except Exception as e:
        print("[ERROR] " + str(e))
        return False

def convert_markdown_to_html(md_content):
    """Simple markdown to HTML converter"""
    import re

    html = md_content

    # Headers
    html = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)

    # Bold and italic
    html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
    html = re.sub(r'__(.*?)__', r'<strong>\1</strong>', html)
    html = re.sub(r'_(.*?)_', r'<em>\1</em>', html)

    # Code
    html = re.sub(r'`(.*?)`', r'<code>\1</code>', html)

    # Links
    html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', html)

    # Line breaks
    html = html.replace('\n\n', '</p><p>')
    html = '<p>' + html + '</p>'

    # Horizontal rule
    html = re.sub(r'^---+$', '<hr>', html, flags=re.MULTILINE)

    return html

if __name__ == "__main__":
    success = convert_md_to_pdf()
    sys.exit(0 if success else 1)
