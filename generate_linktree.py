import json
import re

# Read the notebook
with open('codes.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']

questions = []
current_q = None

# the second cell contains imports, let's capture it to prepend to all codes or put it globally.
imports_code = ""
if len(cells) > 1 and cells[1]['cell_type'] == 'code':
    imports_code = "".join(cells[1]['source'])

for cell in cells:
    if cell['cell_type'] == 'markdown':
        source = "".join(cell['source'])
        if source.startswith('## Q'):
            # parse title and algorithm
            lines = source.split('\n')
            title = lines[0].replace('## ', '').strip()
            # find algorithm
            algo_start = -1
            for i, line in enumerate(lines):
                if '**Algorithm**' in line:
                    algo_start = i + 1
                    break
            algo = ""
            if algo_start != -1:
                algo = "\n".join(lines[algo_start:]).strip()
            
            current_q = {'title': title, 'algo': algo, 'code': ''}
            questions.append(current_q)
    elif cell['cell_type'] == 'code':
        if current_q is not None and not current_q['code']:
            source = "".join(cell['source'])
            current_q['code'] = source

# Build HTML
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Digital Image Processing Lab Codes</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Fira+Code&display=swap');
        
        :root {{
            --bg-color: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --accent: #3b82f6;
            --accent-hover: #2563eb;
            --glass-border: rgba(255, 255, 255, 0.1);
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Inter', sans-serif;
            background: var(--bg-color);
            background-image: 
                radial-gradient(at 0% 0%, hsla(253,16%,7%,1) 0, transparent 50%), 
                radial-gradient(at 50% 0%, hsla(225,39%,30%,0.3) 0, transparent 50%), 
                radial-gradient(at 100% 0%, hsla(339,49%,30%,0.3) 0, transparent 50%);
            background-attachment: fixed;
            color: var(--text-main);
            min-height: 100vh;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}

        header {{
            text-align: center;
            margin-bottom: 3rem;
            animation: fadeInDown 1s ease-out;
        }}

        h1 {{
            font-size: 2.5rem;
            font-weight: 800;
            background: linear-gradient(to right, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}

        .subtitle {{
            color: var(--text-muted);
            font-size: 1.1rem;
        }}

        .tree-container {{
            width: 100%;
            max-width: 800px;
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }}

        .q-card {{
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 1.5rem;
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s ease;
            animation: fadeInUp 0.6s ease-out backwards;
        }}

        .q-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
            border-color: rgba(255, 255, 255, 0.2);
        }}

        .q-header {{
            cursor: pointer;
            position: relative;
        }}

        .q-title {{
            font-size: 1.25rem;
            font-weight: 600;
            color: #e2e8f0;
            margin-bottom: 0.5rem;
            padding-right: 2rem;
        }}

        .algo-text {{
            white-space: pre-wrap;
            font-size: 0.95rem;
            line-height: 1.5;
            color: #cbd5e1;
            padding-right: 2rem;
            margin-bottom: 0.5rem;
        }}

        .q-header::after {{
            content: '+';
            position: absolute;
            top: 0;
            right: 0;
            font-size: 1.5rem;
            color: var(--accent);
            transition: transform 0.3s ease;
        }}

        .q-card.active .q-header::after {{
            transform: rotate(45deg);
        }}

        .q-content {{
            display: none;
            margin-top: 1rem;
            border-top: 1px solid var(--glass-border);
            padding-top: 1rem;
        }}

        .q-card.active .q-content {{
            display: block;
            animation: fadeIn 0.4s ease-out;
        }}

        .section-title {{
            font-size: 1rem;
            color: #cbd5e1;
            margin-bottom: 0.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .algo-box, .code-box {{
            background: rgba(15, 23, 42, 0.6);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1rem;
            position: relative;
            border: 1px solid rgba(255,255,255,0.05);
        }}

        .algo-box {{
            white-space: pre-wrap;
            font-size: 0.95rem;
            line-height: 1.5;
            color: #cbd5e1;
        }}

        .code-box {{
            font-family: 'Fira Code', monospace;
            font-size: 0.9rem;
            color: #a5b4fc;
            overflow-x: auto;
            white-space: pre;
        }}

        .copy-btn {{
            background: var(--accent);
            color: white;
            border: none;
            border-radius: 6px;
            padding: 0.4rem 0.8rem;
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s, transform 0.1s;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }}

        .copy-btn:hover {{
            background: var(--accent-hover);
        }}

        .copy-btn:active {{
            transform: scale(0.95);
        }}

        .copy-btn svg {{
            width: 14px;
            height: 14px;
            fill: currentColor;
        }}

        @keyframes fadeInDown {{
            from {{ opacity: 0; transform: translateY(-20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
        
        .global-imports {{
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
        }}

    </style>
</head>
<body>

    <header>
        <h1>DIP Lab Codes</h1>
        <div class="subtitle">Complete Collection of Questions, Algorithms, and Code</div>
    </header>

    <div class="tree-container">
"""

if imports_code:
    escaped_imports = imports_code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    html += f"""
        <div class="global-imports">
            <div class="section-title">
                <span>Global Imports (Required for all codes)</span>
                <button class="copy-btn" onclick="copyText('global-imports-code', this)">
                    <svg viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
                    Copy
                </button>
            </div>
            <div class="code-box" id="global-imports-code">{escaped_imports}</div>
        </div>
    """

for i, q in enumerate(questions):
    delay = i * 0.05
    title = q['title']
    algo = q['algo'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    code = q['code'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    
    html += f"""
        <div class="q-card" style="animation-delay: {delay}s">
            <div class="q-header" onclick="this.parentElement.classList.toggle('active')">
                <div class="q-title">{title}</div>
                <div class="algo-text">{algo}</div>
            </div>
            <div class="q-content">
                <div class="section-title">
                    <span>Code</span>
                    <button class="copy-btn" onclick="copyText('code-{i}', this)">
                        <svg viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>
                        Copy Code
                    </button>
                </div>
                <div class="code-box" id="code-{i}">{code}</div>
            </div>
        </div>
    """

html += """
    </div>

    <script>
        function copyText(elementId, btnElement) {
            const textToCopy = document.getElementById(elementId).innerText;
            navigator.clipboard.writeText(textToCopy).then(() => {
                const originalHTML = btnElement.innerHTML;
                btnElement.innerHTML = `<svg viewBox="0 0 24 24"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg> Copied!`;
                btnElement.style.background = "#10b981"; // success green
                setTimeout(() => {
                    btnElement.innerHTML = originalHTML;
                    btnElement.style.background = "";
                }, 2000);
            }).catch(err => {
                console.error('Failed to copy: ', err);
                btnElement.innerText = "Failed";
                btnElement.style.background = "#ef4444"; // error red
            });
        }
    </script>
</body>
</html>
"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("HTML link tree generated at index.html")
