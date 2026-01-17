#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日区邪修半自动化助手 v2.0
新增：历史记录 + 数据统计
"""

import webbrowser
import urllib.parse
import os
import json
from datetime import datetime, date

try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False

# ============== 配置 ==============
SEARCH_PARAMS = {"lang": "ja", "within_time": "4h", "min_faves": "4000"}
GEMINI_URL = "https://gemini.google.com/app"
TARGET_REPLIES = 15
DATA_FILE = os.path.join(os.path.dirname(__file__), "history.json")

PROMPT_TEMPLATE = '''你是一位深谙日本区生态的运营专家。我正在执行"日区邪修"策略，需要你帮我生成高质量的日语回复。

【原帖内容】
{post_content}

【要求】
请生成3条不同风格的日语回复：

**方案A - 共鸣/吐槽**（地道口语）
- 使用网络用语如 w、草、それな、マジで 等

**方案B - 角色/剧情梗**（圈内黑话）
- 如果是动漫/游戏相关，使用圈内梗

**方案C - 短小精悍**（抢前排）
- 5-15个字符，如：草、わかる、神、天才かよ

请确保语言地道自然，带有情绪价值。
'''

# ============== 数据管理 ==============
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"history": [], "stats": {}}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_reply_record(post_preview):
    data = load_data()
    today = str(date.today())
    record = {"date": today, "time": datetime.now().strftime("%H:%M"), "post": post_preview[:50]}
    data["history"].append(record)
    data["stats"][today] = data["stats"].get(today, 0) + 1
    save_data(data)
    return data["stats"][today]

def get_stats():
    data = load_data()
    today = str(date.today())
    total = len(data["history"])
    today_count = data["stats"].get(today, 0)
    # 最近7天
    recent_days = sorted(data["stats"].keys())[-7:]
    recent_total = sum(data["stats"].get(d, 0) for d in recent_days)
    return {"total": total, "today": today_count, "week": recent_total}

def check_duplicate(post_content):
    data = load_data()
    preview = post_content[:50]
    for record in data["history"][-100:]:  # 检查最近100条
        if record.get("post", "")[:30] == preview[:30]:
            return True
    return False

# ============== 工具函数 ==============
def copy_to_clipboard(text):
    if HAS_PYPERCLIP:
        pyperclip.copy(text)
        return True
    try:
        import subprocess
        p = subprocess.Popen(['clip'], stdin=subprocess.PIPE, shell=True)
        p.communicate(text.encode('utf-16le'))
        return True
    except:
        return False

def get_search_url():
    query = f"lang:{SEARCH_PARAMS['lang']} within_time:{SEARCH_PARAMS['within_time']} min_faves:{SEARCH_PARAMS['min_faves']} -is:retweet"
    return f"https://x.com/search?q={urllib.parse.quote(query)}&src=typed_query&f=top"

def print_header():
    stats = get_stats()
    print("\n" + "="*60)
    print("[JP] 日区邪修半自动化助手 v2.0")
    print("="*60)
    print(f"[时间] {datetime.now().strftime('%Y-%m-%d %H:%M')} | [目标] {TARGET_REPLIES}条")
    print(f"[统计] 今日: {stats['today']}条 | 本周: {stats['week']}条 | 累计: {stats['total']}条")
    print("="*60)

def print_menu():
    print("\n[菜单]")
    print("  [1] 搜索热帖  [2] 生成Prompt  [3] Gemini")
    print("  [4] 统计数据  [5] 历史记录    [0] 退出")

def show_stats():
    stats = get_stats()
    data = load_data()
    print("\n" + "="*40)
    print("[数据统计]")
    print("="*40)
    print(f"  今日回复: {stats['today']} 条")
    print(f"  本周回复: {stats['week']} 条")
    print(f"  累计回复: {stats['total']} 条")
    print("\n最近7天趋势:")
    for d in sorted(data["stats"].keys())[-7:]:
        count = data["stats"][d]
        bar = "#" * min(count, 20)
        print(f"  {d}: {bar} {count}")

def show_history():
    data = load_data()
    print("\n" + "="*40)
    print("[最近10条回复记录]")
    print("="*40)
    for r in data["history"][-10:]:
        print(f"  [{r['date']} {r['time']}] {r['post'][:30]}...")

last_post = ""

def generate_prompt():
    global last_post
    print("\n[粘贴帖子内容，两次回车结束]:")
    lines, empty = [], 0
    while True:
        try:
            line = input()
            if line == "":
                empty += 1
                if empty >= 2: break
            else:
                empty = 0
                lines.append(line)
        except EOFError:
            break
    
    post = "\n".join(lines)
    if not post.strip():
        print("[X] 内容为空")
        return
    
    if check_duplicate(post):
        print("[!] 检测到重复帖子！建议换一个")
    
    last_post = post
    prompt = PROMPT_TEMPLATE.format(post_content=post)
    if copy_to_clipboard(prompt):
        print("[OK] Prompt已复制！按[3]打开Gemini")
    else:
        print(prompt)

def main():
    global last_post
    print_header()
    reply_count = 0
    
    while True:
        print(f"\n[本轮] {reply_count}/{TARGET_REPLIES}")
        print_menu()
        choice = input("\n选项: ").strip()
        
        if choice == "1":
            webbrowser.open(get_search_url())
            print("[OK] 已打开X搜索")
        elif choice == "2":
            generate_prompt()
        elif choice == "3":
            webbrowser.open(GEMINI_URL)
            print("[OK] 已打开Gemini")
            done = input("发布后按回车记录(n跳过): ").strip().lower()
            if done != 'n' and last_post:
                today_count = add_reply_record(last_post)
                reply_count += 1
                print(f"[OK] 已记录! 今日第{today_count}条")
                last_post = ""
        elif choice == "4":
            show_stats()
        elif choice == "5":
            show_history()
        elif choice == "0":
            print("再见!")
            break

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[ERR] 错误: {e}")
        input("按回车退出...")
