import http.client
import json
import subprocess
import sys
import os
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

def handler(event, context):
    # Set up the Streamlit command
    cmd = f"streamlit run {os.path.join(os.getcwd(), 'app.py')}"
    
    try:
        # Run the Streamlit app and capture output
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd=os.getcwd()
        )
        
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'text/html'},
            'body': result.stdout if result.stdout else result.stderr
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': str(e)
        }
