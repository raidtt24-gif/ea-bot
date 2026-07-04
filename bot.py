import os
import time
import json
import urllib.request
import urllib.error

BOT_TOKEN = "8770824530:AAFqrPDiqQfKjYMgF9KWZ9H8sc9G8Rc8BAQ"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

def read_file(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return [line.strip() for line in f if line.strip()]

def write_file(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(data))

def generate_all_emails(list1, list2, domains):
    results = set()
    separators = ['', '-', '.', '_']
    years = list(range(1970, 2031))
    numbers = list(range(0, 1000))
    extra_words = ['PLAY', 'PLAYSTATION', 'PLAYSTATION3', 'PS3', 'PSN']
    for first in list1:
        for second in list2:
            results.add(first + second)
            for sep in separators:
                if sep:
                    results.add(first + sep + second)
                    results.add(second + sep + first)
            for num in numbers:
                for sep in separators:
                    if sep:
                        results.add(first + sep + second + sep + str(num))
                        results.add(first + sep + str(num))
                    else:
                        results.add(first + second + str(num))
                        results.add(first + str(num))
            for year in years:
                for sep in separators:
                    if sep:
                        results.add(first + sep + second + sep + str(year))
                        results.add(first + sep + str(year))
                    else:
                        results.add(first + second + str(year))
                        results.add(first + str(year))
            results.add(first + first)
            results.add(second + second)
            results.add(first + second + first)
            results.add(second + first + second)
            for extra in extra_words:
                for sep in separators:
                    if sep:
                        results.add(first + sep + extra)
                        results.add(second + sep + extra)
                        results.add(first + sep + second + sep + extra)
                    else:
                        results.add(first + extra)
                        results.add(second + extra)
                        results.add(first + second + extra)
            for sep1 in ['-', '.', '_']:
                for sep2 in ['-', '.', '_']:
                    results.add(first + sep1 + second + sep2 + '0')
                    results.add(first + sep1 + second + sep2 + '100')
                    results.add(first + sep1 + second + sep2 + '123')
                    results.add(first + sep1 + second + sep2 + '2026')
                    for num in numbers[:100]:
                        results.add(first + sep1 + second + sep2 + str(num))
            for extra in extra_words:
                for sep1 in ['-', '.', '_']:
                    for sep2 in ['-', '.', '_']:
                        results.add(first + sep1 + second + sep2 + extra)
            for num in numbers[:100]:
                results.add(first + second + str(num))
            for sep in ['-', '.', '_']:
                results.add(first + sep + second)
                results.add(first + second)
    final = []
    for email in results:
        for domain in domains:
            final.append(email + domain)
    return list(set(final))

def check_ea(email):
    try:
        url = f'https://signin.ea.com/p/{email}'
        req = urllib.request.Request(url, method='HEAD')
        req.add_header('User-Agent', 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0)')
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except:
        return False

def check_ms(email):
    try:
        url = 'https://login.live.com/GetCredentialType.srf'
        data = json.dumps({"Username": email}).encode('utf-8')
        req = urllib.request.Request(url, data=data, method='POST')
        req.add_header('Content-Type', 'application/json')
        with urllib.request.urlopen(req, timeout=6) as resp:
            result = json.loads(resp.read().decode())
            if result.get('IfExistsResult') == 0:
                return 'available'
            elif result.get('IfExistsResult') == 1:
                return 'not_available'
            else:
                return 'error'
    except:
        return 'error'

def send_message(chat_id, text):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = f"chat_id={chat_id}&text={text}&parse_mode=Markdown"
        req = urllib.request.Request(url, data=data.encode('utf-8'), method='POST')
        urllib.request.urlopen(req, timeout=10)
        return True
    except:
        return False

def get_updates(offset=None):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        if offset:
            url += f"?offset={offset}"
        req = urllib.request.Request(url, method='GET')
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            return data.get('result', [])
    except:
        return []

def process_command(chat_id, text):
    if text == "/start":
        send_message(chat_id, """
🤖 **بوت EA + Outlook Checker**

📌 **الأوامر المتاحة:**
/generate - توليد إيميلات من list1 و list2
/check_ea - فحص EA
/check_ms - فحص Microsoft
/stats - عرض الإحصائيات
/export - تصدير النتائج
/help - المساعدة
        """)
    elif text == "/generate":
        list1 = read_file(os.path.join(DATA_DIR, 'list1.txt'))
        list2 = read_file(os.path.join(DATA_DIR, 'list2.txt'))
        if not list1 or not list2:
            send_message(chat_id, "❌ list1.txt أو list2.txt فارغ! أضف كلمات في مجلد data/")
            return
        domains = ['@hotmail.com', '@outlook.com', '@live.com', '@msn.com']
        emails = generate_all_emails(list1, list2, domains)
        write_file(os.path.join(DATA_DIR, 'emails.txt'), emails)
        send_message(chat_id, f"✅ تم توليد {len(emails)} إيميل\n📁 حفظ في emails.txt")
    elif text == "/check_ea":
        emails = read_file(os.path.join(DATA_DIR, 'emails.txt'))
        if not emails:
            send_message(chat_id, "❌ لا توجد إيميلات! استخدم /generate أولاً")
            return
        send_message(chat_id, f"▶️ بدء فحص {len(emails)} إيميل مع EA...")
        linked, not_linked = [], []
        for i, email in enumerate(emails):
            if check_ea(email):
                linked.append(email)
            else:
                not_linked.append(email)
            if (i+1) % 20 == 0 or (i+1) == len(emails):
                send_message(chat_id, f"📊 {i+1}/{len(emails)} - مرتبط: {len(linked)}")
        write_file(os.path.join(DATA_DIR, 'Linked.txt'), linked)
        write_file(os.path.join(DATA_DIR, 'NotLinked.txt'), not_linked)
        send_message(chat_id, f"✅ مرتبط: {len(linked)}\n❌ غير مرتبط: {len(not_linked)}")
    elif text == "/check_ms":
        emails = read_file(os.path.join(DATA_DIR, 'NotLinked.txt'))
        if not emails:
            send_message(chat_id, "❌ لا توجد إيميلات غير مرتبطة! استخدم /check_ea أولاً")
            return
        send_message(chat_id, f"▶️ بدء فحص {len(emails)} إيميل مع Microsoft...")
        available, not_available, errors = [], [], []
        for i, email in enumerate(emails):
            result = check_ms(email)
            if result == 'available':
                available.append(email)
            elif result == 'not_available':
                not_available.append(email)
            else:
                errors.append(email)
            if (i+1) % 20 == 0 or (i+1) == len(emails):
                send_message(chat_id, f"📊 {i+1}/{len(emails)} - متاح: {len(available)}")
        write_file(os.path.join(DATA_DIR, 'Available.txt'), available)
        write_file(os.path.join(DATA_DIR, 'NotAvailable.txt'), not_available)
        write_file(os.path.join(DATA_DIR, 'Errors.txt'), errors)
        send_message(chat_id, f"✅ متاح: {len(available)}\n❌ غير متاح: {len(not_available)}\n⚠️ أخطاء: {len(errors)}")
    elif text == "/stats":
        files = {
            'emails.txt': '📧 الإيميلات الكلي',
            'Linked.txt': '🔗 مرتبط بـ EA',
            'NotLinked.txt': '❌ غير مرتبط',
            'Available.txt': '📤 متاح',
            'NotAvailable.txt': '📥 غير متاح',
            'Errors.txt': '⚠️ أخطاء'
        }
        msg = "📊 **الإحصائيات:**\n\n"
        for f, label in files.items():
            count = len(read_file(os.path.join(DATA_DIR, f)))
            msg += f"{label}: {count}\n"
        send_message(chat_id, msg)
    elif text == "/export":
        files = ['emails.txt', 'Linked.txt', 'NotLinked.txt', 'Available.txt', 'NotAvailable.txt', 'Errors.txt']
        sent = 0
        for f in files:
            path = os.path.join(DATA_DIR, f)
            if os.path.exists(path) and os.path.getsize(path) > 0:
                send_message(chat_id, f"📄 {f}: {len(read_file(path))} سطر")
                sent += 1
        if sent == 0:
            send_message(chat_id, "❌ لا توجد ملفات")
    elif text == "/help":
        send_message(chat_id, """
🤖 **الأوامر:**
/generate - توليد إيميلات
/check_ea - فحص EA
/check_ms - فحص Microsoft
/stats - إحصائيات
/export - تصدير
/help - المساعدة
        """)
    else:
        send_message(chat_id, f"❌ أمر غير معروف: {text}\nاستخدم /help")

def run_bot():
    print("🤖 البوت يعمل بكامل أوامره...")
    print(f"📁 البيانات: {DATA_DIR}")
    last_id = 0
    while True:
        try:
            updates = get_updates(last_id + 1)
            for u in updates:
                if u['update_id'] > last_id:
                    last_id = u['update_id']
                msg = u.get('message', {})
                chat_id = msg.get('chat', {}).get('id')
                text = msg.get('text', '')
                if chat_id and text:
                    print(f"📩 {text}")
                    process_command(chat_id, text)
            time.sleep(2)
        except Exception as e:
            print(f"❌ {e}")
            time.sleep(5)

if __name__ == '__main__':
    run_bot()
