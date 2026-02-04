from pathlib import Path

from setuptools import find_packages, setup


def read_requirements(file_path: str) -> list[str]:
    """Read requirements file and return dependency list"""
    req_file = Path(__file__).parent / 'requirements' / file_path
    if not req_file.exists():
        return []

    requirements = []
    with open(req_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if line and not line.startswith('#'):
                requirements.append(line)
    return requirements


# Read core dependencies
core_requirements = read_requirements('core.txt')
openai_requirements = read_requirements('openai.txt')
vllm_requirements = read_requirements('vllm.txt')

# Basic installation only includes core dependencies
install_requires = core_requirements

# Define optional dependency groups
extras_require = {
    'openai': openai_requirements,
    'vllm': vllm_requirements,
    'all': openai_requirements + vllm_requirements,
}

setup(
    name='mineru_html',
    version='1.0.0',
    packages=find_packages(include=['mineru_html*']),
    include_package_data=True,
    install_requires=install_requires,
    extras_require=extras_require,
)
