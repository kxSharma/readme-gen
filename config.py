CODE_EXTENSIONS = [
    '.py', '.js', '.jsx', '.ts', '.tsx',
    '.java', '.cpp', '.c', '.h', '.hpp',
    '.go', '.rs', '.rb', '.php', '.swift',
    '.kt', '.scala', '.r', '.m', '.mm',
    '.html', '.css', '.scss', '.sass', '.less',
    '.sql', '.sh', '.bash', '.json', '.yaml', '.yml',
    '.xml', '.toml', '.ini', '.conf', '.vue'
]

SKIP_PATTERNS = [
    '__pycache__', 'node_modules', '.git', '.env',
    'package-lock.json', 'yarn.lock', 'poetry.lock',
    '.pyc', '.pyo', '.pyd', '.so', '.dll', '.dylib',
    'venv', 'env', 'ENV', 'virtualenv',
    '.vscode', '.idea', '.vs', '.sublime-project',
    'dist', 'build', 'target', 'out', '.next',
    'coverage', '.pytest_cache', '.mypy_cache',
    'logs', '*.log', '.DS_Store', 'Thumbs.db',
    'min.js', 'bundle.js'
]

IMPORTANT_FILE_PATTERNS = [
    'main', 'app', 'index', 'server', 
    'package.json', 'requirements.txt', 'setup.py',
    'Dockerfile', 'docker-compose', 'Makefile',
    'config', 'settings', 'api', 'routes',
    'models', 'views', 'controllers', 'components',
    'service', 'handler', 'middleware', 'utils'
]

MAX_IMPORTANT_FILES = 20
MAX_FILE_CONTENT_LENGTH = 8000

POPULAR_MODELS = [
    {
        'name': 'GPT-3.5 Turbo',
        'id': 'openai/gpt-3.5-turbo',
        'description': 'Fast and affordable, good for most projects',
        'cost': 'Very cheap'
    },
    {
        'name': 'GPT-4',
        'id': 'openai/gpt-4',
        'description': 'Best quality, more detailed analysis',
        'cost': 'Expensive'
    },
    {
        'name': 'Claude 3.5 Sonnet',
        'id': 'anthropic/claude-3.5-sonnet',
        'description': 'Excellent code understanding',
        'cost': 'Moderate'
    },
    {
        'name': 'Gemini Pro',
        'id': 'google/gemini-pro',
        'description': 'Free tier available, good performance',
        'cost': 'Free/Cheap'
    },
    {
        'name': 'Llama 3 70B',
        'id': 'meta-llama/llama-3-70b-instruct',
        'description': 'Open source, fast and capable',
        'cost': 'Cheap'
    }
]

DEFAULT_MODEL = "openai/gpt-3.5-turbo"
FILE_SUMMARY_MAX_TOKENS = 250
README_GENERATION_MAX_TOKENS = 2500
README_OUTPUT_PATH = "README.md"
