#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日区邪修半自动化助手
Japan Reply Helper - Semi-automatic tool for X Japan trending replies

功能：
1. 自动打开X高级搜索（日区热帖）
2. 生成Gemini Prompt并复制到剪贴板
3. 辅助用户快速完成回复流程
"""

import webbrowser
import urllib.parse
import sys
import time
from datetime import datetime

# 尝试导入pyperclip，如果失败则使用备用方案
try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False
    print("⚠️ pyperclip未安装，将使用系统剪贴板备用方案")

# ============== 配置 ==============

# X高级搜索参数
SEARCH_PARAMS = {
    "lang": "ja",
    "within_time": "4h",
    "min_faves": "4000",
    "exclude": "retweet"
}

# Gemini网页URL
GEMINI_URL = "https://gemini.google.com/app"

# 目标回复数量
TARGET_REPLIES = 15  # 10-20条之间

# ============== Prompt模板 ==============

PROMPT_TEMPLATE = '''你是一位深谙日本区生态的运营专家。我正在执行"日区邪修"策略，需要你帮我生成高质量的日语回复。

【原帖内容】
{post_content}

【要求】
请生成3条不同风格的日语回复：

**方案A - 共鸣/吐槽**（地道口语）
- 使用网络用语如 w、草、それな、マジで 等
- 表达强烈的情绪共鸣
- 让日本网友感觉是同类人

**方案B - 角色/剧情梗**（圈内黑话）
- 如果是动漫/游戏/影视相关，使用圈内梗
- 自然融入角色扮演元素
- 体现对内容的深度理解

**方案C - 短小精悍**（抢前排）
- 5-15个字符
- 简洁有力，适合抢热评
- 如：草、わかる、これ、神、天才かよ

请确保：
1. 语言地道自然，绝对不要机翻感
2. 带有情绪价值，让人想点赞
3. 符合日本网民的表达习惯
4. 适当使用表情符号（不要过多）
'''

# ============== 工具函数 ==============

def copy_to_clipboard(text):
    """复制文本到剪贴板"""
    if HAS_PYPERCLIP:
        pyperclip.copy(text)
        return True
    else:
        # Windows备用方案
        try:
            import subprocess
            process = subprocess.Popen(['clip'], stdin=subprocess.PIPE, shell=True)
            process.communicate(text.encode('utf-16le'))
            return True
        except Exception as e:
            print(f"❌ 复制失败: {e}")
            return False

def get_search_url():
    """生成X高级搜索URL"""
    # 构建搜索查询
    query_parts = [
        f"lang:{SEARCH_PARAMS['lang']}",
        f"within_time:{SEARCH_PARAMS['within_time']}",
        f"min_faves:{SEARCH_PARAMS['min_faves']}",
        "-is:retweet"
    ]
    query = " ".join(query_parts)
    
    # URL编码
    encoded_query = urllib.parse.quote(query)
    
    # 返回完整URL
    return f"https://x.com/search?q={encoded_query}&src=typed_query&f=top"

def print_header():
    """打印程序头部"""
    print("\n" + "="*60)
    print("🇯🇵 日区邪修半自动化助手 v1.0")
    print("="*60)
    print(f"📅 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 目标回复: {TARGET_REPLIES} 条")
    print("="*60 + "\n")

def print_menu():
    """打印主菜单"""
    print("\n📋 操作菜单:")
    print("-" * 40)
    print("  [1] 🔍 打开X搜索页面（日区热帖）")
    print("  [2] 📝 生成Gemini Prompt（输入帖子内容）")
    print("  [3] 🤖 打开Gemini网页")
    print("  [4] 📊 查看操作指南")
    print("  [5] 🔄 重新开始计数")
    print("  [0] 🚪 退出程序")
    print("-" * 40)

def show_guide():
    """显示操作指南"""
    print("\n" + "="*60)
    print("📖 操作指南")
    print("="*60)
    print("""
【第一步：寻找热帖】
1. 按 [1] 打开X搜索页面
2. 浏览搜索结果，寻找符合条件的帖子：
   ✓ 发布时间：2-8小时内
   ✓ 点赞数：正在快速增长
   ✓ 回复数：少于30条
   ✓ 内容：有话题性、可评论

【第二步：生成回复】
1. 复制你选中的帖子内容
2. 按 [2] 输入帖子内容，生成Prompt
3. 按 [3] 打开Gemini网页
4. 在Gemini中粘贴Prompt（Ctrl+V）
5. 等待Gemini生成3条回复建议

【第三步：发布回复】
1. 选择最合适的回复（或组合修改）
2. 返回X帖子页面
3. 发布回复
4. 每个帖子可发布1-3条不同回复

【注意事项】
⚠️ 不要连续快速发布，保持自然节奏
⚠️ 适当修改AI回复，加入个人风格
⚠️ 如果帖子回复数已超过30，换下一个
""")
    print("="*60)

def generate_prompt():
    """生成Gemini Prompt"""
    print("\n📝 请粘贴帖子内容（输入完成后按两次回车）:")
    print("-" * 40)
    
    lines = []
    empty_count = 0
    
    while True:
        try:
            line = input()
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
            else:
                empty_count = 0
                lines.append(line)
        except EOFError:
            break
    
    post_content = "\n".join(lines)
    
    if not post_content.strip():
        print("❌ 帖子内容为空，请重新输入")
        return
    
    # 生成完整Prompt
    full_prompt = PROMPT_TEMPLATE.format(post_content=post_content)
    
    # 复制到剪贴板
    if copy_to_clipboard(full_prompt):
        print("\n✅ Prompt已复制到剪贴板！")
        print("👉 现在可以按 [3] 打开Gemini，然后粘贴（Ctrl+V）")
    else:
        print("\n⚠️ 无法自动复制，请手动复制以下内容：")
        print("-" * 40)
        print(full_prompt)
        print("-" * 40)

def main():
    """主函数"""
    print_header()
    
    reply_count = 0
    
    while True:
        print(f"\n📈 本轮已回复: {reply_count}/{TARGET_REPLIES} 条")
        print_menu()
        
        try:
            choice = input("\n请输入选项 [0-5]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 再见！")
            break
        
        if choice == "1":
            # 打开X搜索
            url = get_search_url()
            print(f"\n🔍 正在打开X搜索页面...")
            print(f"   搜索条件: lang:ja within_time:4h min_faves:4000")
            webbrowser.open(url)
            print("✅ 已在浏览器中打开")
            
        elif choice == "2":
            # 生成Prompt
            generate_prompt()
            
        elif choice == "3":
            # 打开Gemini
            print(f"\n🤖 正在打开Gemini...")
            webbrowser.open(GEMINI_URL)
            print("✅ 已在浏览器中打开Gemini")
            print("👉 请粘贴Prompt（Ctrl+V）并等待回复")
            
            # 询问是否完成一条回复
            try:
                done = input("\n发布回复后按回车记录，或输入 'n' 跳过: ").strip().lower()
                if done != 'n':
                    reply_count += 1
                    print(f"📊 已记录！当前进度: {reply_count}/{TARGET_REPLIES}")
                    
                    if reply_count >= TARGET_REPLIES:
                        print("\n🎉 恭喜！本轮目标已完成！")
                        try:
                            cont = input("继续操作？(y/n): ").strip().lower()
                            if cont != 'y':
                                print("👋 辛苦了，下次再见！")
                                break
                        except:
                            break
            except:
                pass
                
        elif choice == "4":
            # 显示指南
            show_guide()
            
        elif choice == "5":
            # 重置计数
            reply_count = 0
            print("🔄 计数已重置")
            
        elif choice == "0":
            print("\n👋 再见！祝你流量爆棚！")
            break
            
        else:
            print("❌ 无效选项，请重新输入")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
        input("按回车键退出...")
