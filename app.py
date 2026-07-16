"""
AI GitHub README Advisor
Author: Sanjeev S Chakrapani
Domain: Python and Generative AI

A Streamlit application that takes project details and generates a
complete, ready-to-commit README.md with project-type-aware structure.

Run:
    pip install -r L26_requirements.txt
    streamlit run L26_app.py
"""

import streamlit as st
import json
import os
from typing import List, Dict, Set


# ============================================================
# SECTION TEMPLATES
# ============================================================
def load_templates() -> Dict:
    try:
        with open('L26_templates.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return DEFAULT_TEMPLATES


DEFAULT_TEMPLATES = {
    'features': {
        'cli': ['⚡ Blazing fast — built for performance', '🎨 Beautiful output formatting',
                '🔧 Highly configurable via flags and config file', '📦 Single-binary distribution'],
        'webapp': ['🚀 Modern, responsive UI', '🔐 Secure authentication',
                   '⚡ Real-time updates via WebSockets', '📊 Analytics dashboard'],
        'library': ['🎯 Type-safe API', '📦 Tree-shakeable', '🔌 Plugin architecture', '📚 Extensive docs'],
        'mobile': ['📱 Native iOS and Android performance', '🔔 Push notifications',
                   '💾 Offline-first sync', '🎨 Dark mode'],
        'api': ['🚀 High-throughput REST and GraphQL', '🔐 OAuth 2.0 and JWT auth',
                '📊 Built-in rate limiting', '📚 OpenAPI/Swagger docs'],
        'ml': ['🧠 State-of-the-art accuracy', '⚡ Optimised inference',
               '📊 Built-in evaluation metrics', '🔄 Easy fine-tuning']
    },
    'install_cmds': {
        'Python': 'pip install {name}',
        'JavaScript': 'npm install {name}',
        'TypeScript': 'npm install {name}',
        'Go': 'go get github.com/yourusername/{name}',
        'Rust': 'cargo add {name}',
        'Ruby': 'gem install {name}'
    }
}


# ============================================================
# BADGE GENERATOR
# ============================================================
class BadgeGenerator:
    @staticmethod
    def generate(license_name: str, language: str) -> List[str]:
        license_safe = license_name.replace(' ', '%20')
        return [
            f"![License](https://img.shields.io/badge/license-{license_safe}-blue.svg)",
            f"![Language](https://img.shields.io/badge/lang-{language}-yellow.svg)",
            f"![Build](https://img.shields.io/badge/build-passing-brightgreen.svg)",
            f"![Version](https://img.shields.io/badge/version-1.0.0-orange.svg)"
        ]


# ============================================================
# SECTION COMPOSER
# ============================================================
class SectionComposer:
    """Orders and selects sections appropriate to the project type."""

    def __init__(self, templates: Dict):
        self.templates = templates

    def compose(self, name: str, description: str, project_type: str,
                language: str, stack: Set[str], license_name: str) -> str:
        sections = []

        # Title + badges + tagline
        sections.append(f"# {name}\n")
        sections.append(' '.join(BadgeGenerator.generate(license_name, language)) + '\n')
        sections.append(f"> {description}\n")

        # TOC
        sections.append("## 📋 Table of Contents\n")
        toc = ["Features", "Installation", "Usage", "Configuration", "Contributing", "License"]
        for item in toc:
            sections.append(f"- [{item}](#{item.lower()})")
        sections.append("")

        # Features
        sections.append("## ✨ Features\n")
        for f in self.templates['features'].get(project_type, self.templates['features']['webapp']):
            sections.append(f"- {f}")
        sections.append("")

        # Installation
        sections.append("## 📦 Installation\n")
        install_cmd = self.templates['install_cmds'].get(language, 'pip install {name}').format(name=name)
        sections.append("```bash")
        sections.append(install_cmd)
        sections.append("```\n")

        # Usage
        sections.append("## 🚀 Usage\n")
        sections.append(self._usage_example(name, project_type, language))
        sections.append("")

        # Configuration
        sections.append("## ⚙️ Configuration\n")
        sections.append("Configuration via environment variables or `.env` file:\n")
        sections.append("```env\nAPI_KEY=your-api-key\nLOG_LEVEL=info\nPORT=3000\n```\n")

        # Tech stack
        if stack:
            sections.append("## 🛠️ Tech Stack\n")
            for s in stack:
                sections.append(f"- **{s.capitalize()}**")
            sections.append("")

        # Contributing
        sections.append("## 🤝 Contributing\n")
        sections.append("Contributions are welcome! Please:\n")
        sections.append("1. Fork the repository")
        sections.append("2. Create your feature branch (`git checkout -b feature/AmazingFeature`)")
        sections.append("3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)")
        sections.append("4. Push to the branch (`git push origin feature/AmazingFeature`)")
        sections.append("5. Open a Pull Request\n")

        # License
        sections.append("## 📄 License\n")
        sections.append(f"This project is licensed under the {license_name} License — see the [LICENSE](LICENSE) file.\n")

        sections.append("---")
        sections.append("Made with ❤️")

        return '\n'.join(sections)

    @staticmethod
    def _usage_example(name: str, project_type: str, language: str) -> str:
        if project_type == 'cli':
            return f"```bash\n{name} --input file.md --output result.pdf\n```"
        if project_type == 'library' and language == 'Python':
            return f"```python\nfrom {name.replace('-', '_')} import Client\n\nclient = Client(api_key='your-key')\nresult = client.process(input_data)\nprint(result)\n```"
        if project_type == 'library' and language in ('JavaScript', 'TypeScript'):
            return f"```javascript\nimport {{ Client }} from '{name}';\n\nconst client = new Client({{ apiKey: 'your-key' }});\nconst result = await client.process(inputData);\nconsole.log(result);\n```"
        if project_type == 'api':
            return f"```bash\n# Start the server\n{'uvicorn main:app --reload' if language == 'Python' else 'npm run start'}\n\n# Make a request\ncurl -X POST http://localhost:8000/api/v1/process \\\n  -H 'Content-Type: application/json' \\\n  -d '{{\"input\": \"example\"}}'\n```"
        return "```bash\nnpm run dev\n# Open http://localhost:3000\n```"


# ============================================================
# STREAMLIT UI
# ============================================================
def main():
    st.set_page_config(page_title="GitHub README Advisor", page_icon="📘", layout="wide")
    st.title("📘 AI GitHub README Advisor")
    st.caption("Generate professional READMEs in seconds. Powered by Python and Gen AI.")

    col1, col2, col3 = st.columns(3)
    with col1:
        proj_name = st.text_input("Project Name", "awesome-project")
    with col2:
        language = st.selectbox("Primary Language",
                                ['Python', 'JavaScript', 'TypeScript', 'Go', 'Rust', 'Java', 'Ruby'])
    with col3:
        license_name = st.selectbox("License",
                                    ['MIT', 'Apache-2.0', 'GPL-3.0', 'BSD-3-Clause', 'Unlicense'])

    description = st.text_area("Brief Description",
                               "A blazing-fast CLI tool that converts markdown to beautiful PDF documents.",
                               height=80)

    project_type = st.selectbox("Project Type",
                                ['webapp', 'cli', 'library', 'mobile', 'api', 'ml'],
                                format_func=lambda t: {'webapp': '🌐 Web App', 'cli': '⌨️ CLI Tool',
                                                      'library': '📦 Library', 'mobile': '📱 Mobile App',
                                                      'api': '🔌 API Service', 'ml': '🤖 ML Model'}[t])

    stack_options = ['react', 'vue', 'nodejs', 'express', 'django', 'flask', 'fastapi',
                     'postgres', 'mongodb', 'redis', 'docker', 'aws', 'tailwind']
    stack = set(st.multiselect("Tech Stack", stack_options))

    if st.button("🚀 Generate README", type="primary"):
        templates = load_templates()
        composer = SectionComposer(templates)
        readme = composer.compose(proj_name, description, project_type, language, stack, license_name)

        st.success("✅ README generated")

        tab1, tab2 = st.tabs(["📖 Preview", "📝 Markdown Source"])
        with tab1:
            st.markdown(readme)
        with tab2:
            st.code(readme, language='markdown')

        st.download_button("💾 Download README.md", readme, "README.md", "text/markdown")


if __name__ == "__main__":
    main()
