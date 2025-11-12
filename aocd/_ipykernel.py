import os
import re

import urllib3


def get_ipynb_path():
    """TODO: Implement this function"""
    try:
        from IPython import get_ipython
        from notebook.notebookapp import list_running_servers
        import requests
        import json
        
        # Get the notebook server info
        servers = list(list_running_servers())
        if not servers:
            return None
            
        # Get the kernel ID
        kernel_id = re.search('kernel-(.*).json', 
                            get_ipython().config['IPKernelApp']['connection_file']).group(1)
        
        # Query the server for the notebook path
        url = servers[0]['url']
        sessions_url = f"{url}api/sessions"
        response = requests.get(sessions_url, params={'token': servers[0].get('token', '')})
        
        for session in json.loads(response.text):
            if session['kernel']['id'] == kernel_id:
                return os.path.join(servers[0]['notebook_dir'], session['notebook']['path'])
                
        return None
    except:
        # Fallback: search for .ipynb files in current directory
        try:
            files = [f for f in os.listdir('.') if f.endswith('.ipynb')]
            return files[0] if files else None
        except:
            return None
