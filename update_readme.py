import os

PROBLEM_LIST = ['A', 'B', 'C', 'D', 'E', 'F', 'G']

README_HEADER = """# My AtCoder Solutions

ここにはAtCoderの解答状況が自動で更新されます。

## 解答状況

- ✅ : 正解 (AC)
- 🚧 : 回答中 (ファイル内に `// WIP` または `# WIP` と記載)
- ⬜️ : 未回答 (ファイルなし)

| コンテスト | A | B | C | D | E | F | G |
| --- | --- | --- | --- | --- | --- | --- | --- |
"""

def get_status(filepath):
    if not os.path.exists(filepath):
        return "⬜️"
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if "// WIP" in content or "# WIP" in content:
                return "🚧"
    except Exception:
        pass
    return "✅"

def generate_table():
    table_content = ""
    folders = [f for f in os.listdir('.') if os.path.isdir(f) and f.startswith('ABC')]
    folders.sort(reverse=True)

    for folder in folders:
        row = f"| {folder} |"
        for prob in PROBLEM_LIST:
            cpp_path = os.path.join(folder, f"{prob}.cpp")
            py_path = os.path.join(folder, f"{prob}.py")
            
            if os.path.exists(cpp_path):
                status = get_status(cpp_path)
            elif os.path.exists(py_path):
                status = get_status(py_path)
            else:
                status = "⬜️"
            row += f" {status} |"
        table_content += row + "\n"
    return table_content

if __name__ == "__main__":
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(README_HEADER + generate_table())