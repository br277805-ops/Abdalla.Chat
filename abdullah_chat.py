#!/usr/bin/env python3
# ============================================================
# المشروع   : عبدالله شات (Abdullah Chat)
# الوصف     : مساعد ذكاء اصطناعي للمحادثة والبرمجة
#             باستخدام OpenRouter API مع دعم اللغتين العربية والإنجليزية
# ============================================================

import sys
import os
import platform
import time
import json
from datetime import datetime

# فحص وتثبيت المكتبات المفقودة تلقائياً
try:
    import requests
except ImportError:
    os.system("pip install requests --quiet")
    import requests

try:
    import pyfiglet
except ImportError:
    os.system('pip install pyfiglet --quiet')
    import pyfiglet

try:
    from langdetect import detect
except ImportError:
    os.system('pip install langdetect --quiet')
    from langdetect import detect

# ============================================================
# إعدادات الألوان — أكواد ANSI لتلوين الطرفية
# ============================================================
class colors:
    black = "\033[0;30m"
    red = "\033[0;31m"
    green = "\033[0;32m"
    yellow = "\033[0;33m"
    blue = "\033[0;34m"
    purple = "\033[0;35m"
    cyan = "\033[0;36m"
    white = "\033[0;37m"
    bright_black = "\033[1;30m"
    bright_red = "\033[1;31m"
    bright_green = "\033[1;32m"
    bright_yellow = "\033[1;33m"
    bright_blue = "\033[1;34m"
    bright_purple = "\033[1;35m"
    bright_cyan = "\033[1;36m"
    bright_white = "\033[1;37m"
    reset = "\033[0m"
    bold = "\033[1m"

# ============================================================
# الإعدادات — مسارات الملفات، إعدادات API الافتراضية، اللغات المدعومة
# ============================================================
CONFIG_FILE = "abdullah_config.json"
PROMPT_FILE = "system-prompt.txt"          # ملف تعليمات النظام (شخصية المساعد)
DEFAULT_API_KEY = ""
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "deepseek/deepseek-chat-v3-0324:free"
SITE_URL = "https://github.com/your-repo/abdullah-chat"
SITE_NAME = "Abdullah Chat"
SUPPORTED_LANGUAGES = ["English", "Indonesian", "Spanish", "Arabic", "Thai", "Portuguese"]

DEFAULT_SYSTEM_PROMPT = (
    "You are Abdullah Chat, a helpful, honest AI coding and conversation assistant. "
    "You assist with programming, answer questions clearly, and follow standard AI safety guidelines."
)


# ============================================================
# تحميل الإعدادات من ملف JSON
# ============================================================
def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
                # التأكد من وجود كل المفاتيح المطلوبة (لو الملف قديم أو ناقص)
                defaults = {
                    "api_key": DEFAULT_API_KEY,
                    "base_url": DEFAULT_BASE_URL,
                    "model": DEFAULT_MODEL,
                    "language": "English"
                }
                for key, val in defaults.items():
                    config.setdefault(key, val)
                return config
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "api_key": DEFAULT_API_KEY,
        "base_url": DEFAULT_BASE_URL,
        "model": DEFAULT_MODEL,
        "language": "English"
    }


# ============================================================
# حفظ الإعدادات إلى ملف JSON
# ============================================================
def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


# ============================================================
# عرض شاشة البداية
# ============================================================
def banner():
    try:
        figlet = pyfiglet.Figlet(font="big")
        print(f"{colors.bright_cyan}{figlet.renderText('Abdullah Chat')}{colors.reset}")
    except Exception:
        print(f"{colors.bright_cyan}Abdullah Chat{colors.reset}")
    print(f"{colors.bright_cyan}عبدالله شات{colors.reset}")
    print(f"{colors.yellow}OpenRouter API | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{colors.reset}\n")


def clear_screen():
    os.system("cls" if platform.system() == "Windows" else "clear")


def typing_print(text, delay=0.02):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


# ============================================================
# قائمة اختيار اللغة
# ============================================================
def select_language():
    config = load_config()
    clear_screen()
    banner()

    print(f"{colors.bright_cyan}[ اختيار اللغة / Language Selection ]{colors.reset}")
    print(f"{colors.yellow}اللغة الحالية / Current: {colors.green}{config['language']}{colors.reset}")

    for idx, lang in enumerate(SUPPORTED_LANGUAGES, 1):
        print(f"{colors.green}{idx}. {lang}{colors.reset}")

    while True:
        try:
            raw = input(f"\n{colors.cyan}[>] اختر (1-{len(SUPPORTED_LANGUAGES)}): {colors.reset}")
            choice = int(raw)
            if 1 <= choice <= len(SUPPORTED_LANGUAGES):
                config["language"] = SUPPORTED_LANGUAGES[choice - 1]
                save_config(config)
                print(f"{colors.bright_cyan}تم تعيين اللغة إلى {SUPPORTED_LANGUAGES[choice-1]}{colors.reset}")
                time.sleep(1)
                return
            print(f"{colors.red}اختيار غير صالح! / Invalid selection!{colors.reset}")
        except ValueError:
            print(f"{colors.red}الرجاء إدخال رقم / Please enter a number{colors.reset}")


# ============================================================
# قائمة اختيار النموذج
# ============================================================
def select_model():
    config = load_config()
    clear_screen()
    banner()

    print(f"{colors.bright_cyan}[ إعداد النموذج / Model Configuration ]{colors.reset}")
    print(f"{colors.yellow}النموذج الحالي / Current: {colors.green}{config['model']}{colors.reset}")
    print(f"\n{colors.yellow}1. إدخال معرف نموذج مخصص / Enter custom model ID{colors.reset}")
    print(f"{colors.yellow}2. استخدام الافتراضي / Use default{colors.reset}")
    print(f"{colors.yellow}3. العودة للقائمة / Back to menu{colors.reset}")

    while True:
        choice = input(f"\n{colors.cyan}[>] اختر (1-3): {colors.reset}")
        if choice == "1":
            new_model = input(f"{colors.cyan}أدخل معرف النموذج / Enter model ID: {colors.reset}")
            if new_model.strip():
                config["model"] = new_model.strip()
                save_config(config)
                print(f"{colors.bright_cyan}تم تحديث النموذج / Model updated{colors.reset}")
                time.sleep(1)
                return
        elif choice == "2":
            config["model"] = DEFAULT_MODEL
            save_config(config)
            print(f"{colors.bright_cyan}تم إعادة التعيين للافتراضي / Reset to default{colors.reset}")
            time.sleep(1)
            return
        elif choice == "3":
            return
        else:
            print(f"{colors.red}اختيار غير صالح! / Invalid choice!{colors.reset}")


# ============================================================
# إعداد مفتاح API
# ============================================================
def set_api_key():
    config = load_config()
    clear_screen()
    banner()

    print(f"{colors.bright_cyan}[ إعداد مفتاح API / API Key Configuration ]{colors.reset}")
    current_display = ('*' * 6 + config['api_key'][-4:]) if config['api_key'] else 'غير مضبوط / Not set'
    print(f"{colors.yellow}المفتاح الحالي / Current key: {colors.green}{current_display}{colors.reset}")

    new_key = input(f"\n{colors.cyan}أدخل المفتاح الجديد (أو اتركه فارغاً للإلغاء) / Enter new API key: {colors.reset}")
    if new_key.strip():
        config["api_key"] = new_key.strip()
        save_config(config)
        print(f"{colors.bright_cyan}تم تحديث المفتاح / API key updated{colors.reset}")
        time.sleep(1)


# ============================================================
# تحميل تعليمات النظام (system prompt) من ملف محلي
# ============================================================
def get_system_prompt():
    if not os.path.exists(PROMPT_FILE):
        with open(PROMPT_FILE, "w", encoding="utf-8") as f:
            f.write(DEFAULT_SYSTEM_PROMPT)
        return DEFAULT_SYSTEM_PROMPT

    try:
        with open(PROMPT_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            return content if content else DEFAULT_SYSTEM_PROMPT
    except OSError as e:
        print(f"{colors.red}فشل في قراءة تعليمات النظام: {e}{colors.reset}")
        return DEFAULT_SYSTEM_PROMPT


# ============================================================
# الاتصال بـ OpenRouter API
# ============================================================
def call_api(user_input):
    config = load_config()

    if not config.get("api_key"):
        return f"{colors.red}لم يتم ضبط مفتاح API بعد. اختر '3' من القائمة لإدخاله أولاً. / No API key set — choose option 3 first.{colors.reset}"

    # --- كشف اللغة تلقائياً ---
    try:
        detected_lang = detect(user_input[:500])
        lang_map = {
            'id': 'Indonesian',
            'en': 'English',
            'es': 'Spanish',
            'ar': 'Arabic',
            'th': 'Thai',
            'pt': 'Portuguese'
        }
        detected_lang = lang_map.get(detected_lang, config.get("language", "English"))
        if detected_lang != config["language"]:
            config["language"] = detected_lang
            save_config(config)
    except Exception:
        pass

    try:
        headers = {
            "Authorization": f"Bearer {config['api_key']}",
            "HTTP-Referer": SITE_URL,
            "X-Title": SITE_NAME,
            "Content-Type": "application/json"
        }

        data = {
            "model": config["model"],
            "messages": [
                {"role": "system", "content": get_system_prompt()},
                {"role": "user", "content": user_input}
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }

        response = requests.post(
            f"{config['base_url']}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']

    except requests.exceptions.Timeout:
        return f"{colors.red}انتهت مهلة الاتصال / Request timed out{colors.reset}"
    except requests.exceptions.HTTPError as e:
        return f"{colors.red}خطأ من الخادم / Server error: {e}{colors.reset}"
    except requests.exceptions.RequestException as e:
        return f"{colors.red}خطأ في الاتصال / Connection error: {e}{colors.reset}"
    except (KeyError, IndexError):
        return f"{colors.red}استجابة غير متوقعة من الخادم / Unexpected response format{colors.reset}"


# ============================================================
# حلقة جلسة المحادثة
# ============================================================
def chat_session():
    config = load_config()
    clear_screen()
    banner()

    print(f"{colors.bright_cyan}[ جلسة المحادثة / Chat Session ]{colors.reset}")
    print(f"{colors.yellow}النموذج / Model: {colors.green}{config['model']}{colors.reset}")
    print(f"{colors.yellow}اكتب 'menu' للعودة، 'exit' للخروج، 'clear' لمسح الشاشة{colors.reset}")
    print(f"{colors.yellow}Type 'menu' to return, 'exit' to quit, 'clear' to clear screen{colors.reset}")

    while True:
        try:
            user_input = input(f"\n{colors.cyan}[Abdullah]~[#]> {colors.reset}")

            if not user_input.strip():
                continue

            if user_input.lower() == "exit":
                print(f"{colors.bright_cyan}جاري الخروج... / Exiting...{colors.reset}")
                sys.exit(0)
            elif user_input.lower() == "menu":
                return
            elif user_input.lower() == "clear":
                clear_screen()
                banner()
                print(f"{colors.bright_cyan}[ جلسة المحادثة / Chat Session ]{colors.reset}")
                continue

            response = call_api(user_input)
            if response:
                print(f"\n{colors.bright_cyan}الرد / Response:{colors.reset}\n{colors.white}", end="")
                typing_print(response)
                print(colors.reset, end="")

        except KeyboardInterrupt:
            print(f"\n{colors.red}تم المقاطعة! / Interrupted!{colors.reset}")
            return
        except Exception as e:
            print(f"\n{colors.red}خطأ / Error: {e}{colors.reset}")


# ============================================================
# القائمة الرئيسية
# ============================================================
def main_menu():
    while True:
        config = load_config()
        clear_screen()
        banner()

        print(f"{colors.bright_cyan}[ القائمة الرئيسية / Main Menu ]{colors.reset}")
        print(f"{colors.yellow}1. اللغة / Language: {colors.green}{config['language']}{colors.reset}")
        print(f"{colors.yellow}2. النموذج / Model: {colors.green}{config['model']}{colors.reset}")
        print(f"{colors.yellow}3. تعيين مفتاح API / Set API Key{colors.reset}")
        print(f"{colors.yellow}4. بدء المحادثة / Start Chat{colors.reset}")
        print(f"{colors.yellow}5. خروج / Exit{colors.reset}")

        try:
            choice = input(f"\n{colors.cyan}[>] اختر (1-5): {colors.reset}")

            if choice == "1":
                select_language()
            elif choice == "2":
                select_model()
            elif choice == "3":
                set_api_key()
            elif choice == "4":
                chat_session()
            elif choice == "5":
                print(f"{colors.bright_cyan}جاري الخروج... / Exiting...{colors.reset}")
                sys.exit(0)
            else:
                print(f"{colors.red}اختيار غير صالح! / Invalid selection!{colors.reset}")
                time.sleep(1)

        except KeyboardInterrupt:
            print(f"\n{colors.red}تم المقاطعة! / Interrupted!{colors.reset}")
            sys.exit(1)
        except Exception as e:
            print(f"\n{colors.red}خطأ / Error: {e}{colors.reset}")
            time.sleep(2)


# ============================================================
# نقطة الدخول
# ============================================================
def main():
    if not os.path.exists(CONFIG_FILE):
        save_config(load_config())

    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n{colors.red}تم المقاطعة! جاري الخروج... / Interrupted! Exiting...{colors.reset}")
    except Exception as e:
        print(f"\n{colors.red}خطأ فادح / Fatal error: {e}{colors.reset}")
        sys.exit(1)


if __name__ == "__main__":
    main()
