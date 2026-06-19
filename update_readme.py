import os
import json
import urllib.request

# ===================================================================
# ★ご自身のAtCoderユーザー名（ID）に変えてください
# ===================================================================
USER_ID = "Tom_su"

PROBLEM_LIST = ['a', 'b', 'c', 'd', 'e', 'f', 'g']

README_HEADER = f"""# AtCoderの解答状況

ここにはAtCoderの解答状況が自動で更新されます。

## 解答状況 (ユーザー: {USER_ID})

- ✅ : 正解 (AC)
- 🚧 : 回答中 (提出はあるが、まだACしていない)
- ⬜️ : 未回答 (一度も提出していない)

| コンテスト | A | B | C | D | E | F | G |
| --- | --- | --- | --- | --- | --- | --- | --- |
"""

def fetch_submissions(user_id):
    """AtCoder ProblemsのAPIからユーザーの全提出履歴を取得します"""
    url = f"https://kenkoooo.com/atcoder/atcoder-api/v3/user/submissions?user={user_id}&from=0"
    try:
        headers = {
            'Accept': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 (Bot by https://github.com/nklab-sato/atcoder-solutions)'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"データ取得エラー: {e}")
        return []

def generate_table(submissions):
    # 提出データを (コンテストID, 問題ID) をキーにして整理
    status_map = {}
    for sub in submissions:
        c_id = sub.get('contest_id', '')
        p_id = sub.get('problem_id', '')
        result = sub.get('result', '')
        
        current = status_map.get((c_id, p_id))
        if result == "AC":
            status_map[(c_id, p_id)] = "AC"
        elif current != "AC":
            status_map[(c_id, p_id)] = "WIP"

    table_content = ""
    abc_dir = 'ABC'
    
    # ローカルに ABC フォルダがない場合は空の表を返す
    if not os.path.exists(abc_dir):
        return table_content

    # ABCフォルダ内のサブフォルダ（数字のみ、例: 455）を取得
    folders = [f for f in os.listdir(abc_dir) if os.path.isdir(os.path.join(abc_dir, f)) and f.isdigit()]
    # 最新のコンテスト番号が上に来るように数値としてソート
    folders.sort(key=int, reverse=True)

    for folder in folders:
        contest_id = f"abc{folder}"
        row = f"| ABC {folder} |"
        
        for prob in PROBLEM_LIST:
            # 一般的な問題IDの形式 (例: abc455_a)
            problem_id = f"{contest_id}_{prob}"
            state = status_map.get((contest_id, problem_id))
            
            if state == "AC":
                status = "✅"
            elif state == "WIP":
                status = "🚧"
            else:
                status = "⬜️"
            
            row += f" {status} |"
            
        table_content += row + "\n"
            
    return table_content

if __name__ == "__main__":
    print(f"Fetching submissions for {USER_ID}...")
    subs = fetch_submissions(USER_ID)
    print(f"Found {len(subs)} submissions. Generating table...")
    table = generate_table(subs)
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(README_HEADER + table)
    print("README.md updated successfully.")