import os
import subprocess
import tempfile
import shutil
import time
from urllib.parse import urlparse

def is_github_url(text):
    if text.startswith('http://') or text.startswith('https://'):
        parts = urlparse(text)
        if 'github.com' in parts.netloc:
            return True
    return False

def get_repo_name(url):
    parts = urlparse(url)
    path_parts = parts.path.strip('/').split('/')
    if len(parts) >= 2:
        name = path_parts[1]
        if name.endswith('.git'):
            name = name[:-4]
        return name
    return 'repo'

def force_remove_dir(path):
    if not os.path.exists(path):
        return
    
    max_attempts = 3
    for attempt in range(max_attempts):
        try:
            shutil.rmtree(path, ignore_errors=True)
            time.sleep(0.5)
            
            if not os.path.exists(path):
                return
            
            for root, dirs, files in os.walk(path, topdown=False):
                for name in files:
                    try:
                        file_path = os.path.join(root, name)
                        os.chmod(file_path, 0o777)
                        os.remove(file_path)
                    except:
                        pass
                for name in dirs:
                    try:
                        dir_path = os.path.join(root, name)
                        os.chmod(dir_path, 0o777)
                        os.rmdir(dir_path)
                    except:
                        pass
            
            try:
                os.rmdir(path)
            except:
                pass
                
        except Exception as e:
            if attempt == max_attempts - 1:
                print(f"couldn't remove {path}, continuing anyway")
            time.sleep(1)

def clone_repository(url):
    repo_name = get_repo_name(url)
    temp_dir = tempfile.gettempdir()
    clone_path = os.path.join(temp_dir, f'readme-gen-{repo_name}')
    
    if os.path.exists(clone_path):
        print(f"Removing old clone...")
        force_remove_dir(clone_path)
    
    print(f"cloning {url}")
    print("this might take a bit...")
    
    try:
        result = subprocess.run(
            ['git', 'clone', url, clone_path],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            raise Exception(f"Clone failed: {result.stderr}")
        
        print(f"cloned to {clone_path}")
        return clone_path
    
    except subprocess.TimeoutExpired:
        raise Exception("clone timed out")
    except FileNotFoundError:
        raise Exception("git not found. please install git")
    except Exception as e:
        raise Exception(f"clone error: {str(e)}")

def cleanup_clone(path):
    if path and os.path.exists(path):
        try:
            force_remove_dir(path)
            print(f"cleaned up: {path}")
        except Exception as e:
            print(f"cleanup warning: {str(e)}")
