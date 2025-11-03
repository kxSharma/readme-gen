import os
import pathspec
from config import CODE_EXTENSIONS, SKIP_PATTERNS, IMPORTANT_FILE_PATTERNS, MAX_IMPORTANT_FILES, MAX_FILE_CONTENT_LENGTH

def load_gitignore(path):
    gitignore_path = os.path.join(path, '.gitignore')
    if os.path.exists(gitignore_path):
        with open(gitignore_path, 'r') as f:
            lines = f.read().splitlines()
            return pathspec.PathSpec.from_lines('gitwildmatch', lines)
    return None

def should_skip(path, gitignore):
    for pattern in SKIP_PATTERNS:
        if pattern in path:
            return True
    
    if gitignore and gitignore.match_file(path):
        return True
    
    return False

def get_extension(filename):
    parts = filename.rsplit('.', 1)
    if len(parts) == 2:
        return '.' + parts[1]
    return ''

def is_code(filename):
    ext = get_extension(filename)
    return ext in CODE_EXTENSIONS

def analyze_project(path):
    name = os.path.basename(path)
    gitignore = load_gitignore(path)
    
    file_list = []
    total = 0
    code_count = 0
    langs = {}
    
    for root, dirs, filenames in os.walk(path):
        dirs[:] = [d for d in dirs if not should_skip(d, gitignore)]
        
        for filename in filenames:
            total += 1
            file_path = os.path.join(root, filename)
            rel_path = os.path.relpath(file_path, path)
            
            if should_skip(rel_path, gitignore):
                continue
            
            if is_code(filename):
                code_count += 1
                ext = get_extension(filename)
                
                if ext not in langs:
                    langs[ext] = 0
                langs[ext] += 1
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        lines = len(content.splitlines())
                        
                        if len(content) > MAX_FILE_CONTENT_LENGTH:
                            content = content[:MAX_FILE_CONTENT_LENGTH]
                        
                        file_list.append({
                            'path': rel_path,
                            'extension': ext,
                            'lines': lines,
                            'content': content
                        })
                except:
                    pass
    
    language_list = list(langs.keys())
    
    return {
        'name': name,
        'total_files': total,
        'code_files': code_count,
        'languages': language_list,
        'files': file_list
    }

def get_important_files(project_info):
    files = project_info['files']
    scored = []
    
    for file in files:
        score = 0
        path_lower = file['path'].lower()
        
        for pattern in IMPORTANT_FILE_PATTERNS:
            if pattern in path_lower:
                score += 10
        
        if file['extension'] == '.py':
            score += 2
        elif file['extension'] in ['.js', '.ts', '.jsx', '.tsx']:
            score += 2
        elif file['extension'] == '.json':
            if 'package' in path_lower:
                score += 5
        
        scored.append({'file': file, 'score': score})
    
    scored.sort(key=lambda x: x['score'], reverse=True)
    
    result = []
    count = 0
    for item in scored:
        if count >= MAX_IMPORTANT_FILES:
            break
        result.append(item['file'])
        count += 1
    
    return result
