import requests
import json
import time
import re
import gc
from time import sleep
from datetime import datetime
import psutil

def clear():
    print("\n" * 30)  # Nhe RAM hon os.system()

def write_log(message):
    max_lines = 1000
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}\n"
    with open("log.txt", "a+", encoding="utf-8") as log_file:
        log_file.write(line)

    try:
        with open("log.txt", "r", encoding="utf-8") as log_file:
            lines = log_file.readlines()
        if len(lines) > max_lines:
            with open("log.txt", "w", encoding="utf-8") as log_file:
                log_file.writelines(lines[-max_lines:])
    except:
        pass

def log_memory_usage():
    mem = psutil.virtual_memory()
    write_log(f"[RAM] Dung luong RAM: {mem.percent}% - Con lai: {mem.available // (1024 * 1024)} MB")

def banner():
    print("""
        Tool by Dung Hoang (bo)
        Mua tool lien he zalo:0362504874
        fb :facebook.com/changtraibattuw
██░ ██  ▒█████   ▄▄▄       ███▄    █   ▄████ 
▓██░ ██▒▒██▒  ██▒▒████▄     ██ ▀█   █  ██▒ ▀█▒
▒██▀▀██░▒██░  ██▒▒██  ▀█▄  ▓██  ▀█ ██▒▒██░▄▄▄░
░▓█ ░██ ▒██   ██░░██▄▄▄▄██ ▓██▒  ▐▌██▒░▓█  ██▓
░▓█▒░██▓░ ████▓▒░ ▓█   ▓██▒▒██░   ▓██░░▒▓███▀▒
 ▒ ░░▒░▒░ ▒░▒░▒░  ▒▒   ▓▒█░░ ▒░   ▒ ▒  ░▒   ▒ 
 ▒ ░▒░ ░  ░ ▒ ▒░   ▒   ▒▒ ░░ ░░   ░ ▒░  ░   ░ 
 ░  ░░ ░░ ░ ░ ▒    ░   ▒      ░   ░ ░ ░ ░   ░ 
 ░  ░  ░    ░ ░        ░  ░         ░       ░ 
                                                                                                 
    """)

class Kem:
    def __init__(self, cookie, name):
        self.cookie = cookie
        self.name = name
        self.user_id = self.get_user_id()
        self.fb_dtsg = None
        self.session = requests.Session()
        self.session.headers.update({
            'Cookie': self.cookie,
            'User-Agent': 'Mozilla/5.0'
        })
        self.init_params()

    def get_user_id(self):
        match = re.search(r"c_user=(\d+)", self.cookie)
        if not match:
            raise Exception("Cookie khong hop le")
        return match.group(1)

    def init_params(self):
        urls = ['https://mbasic.facebook.com', 'https://m.facebook.com', 'https://www.facebook.com']
        for url in urls:
            try:
                res = self.session.get(url, timeout=10)
                token = re.search(r'name="fb_dtsg" value="(.*?)"', res.text) or re.search(r'"token":"(.*?)"', res.text)
                if token:
                    self.fb_dtsg = token.group(1)
                    return
            except:
                continue
        raise Exception("Khong lay đuoc fb_dtsg")

    def send_message(self, recipient_id, message):
        ts = int(time.time() * 1000)
        data = {
            'thread_fbid': recipient_id,
            'action_type': 'ma-type:user-generated-message',
            'body': message,
            'client': 'mercury',
            'author': f'fbid:{self.user_id}',
            'timestamp': ts,
            'source': 'source:chat:web',
            'offline_threading_id': str(ts),
            'message_id': str(ts),
            '__user': self.user_id,
            '__a': '1',
            '__req': '1b',
            '__rev': '1015919737',
            'fb_dtsg': self.fb_dtsg
        }

        headers = {
            'Cookie': self.cookie,
            'User-Agent': 'python-http/0.27.0',
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        try:
            res = self.session.post('https://www.facebook.com/messaging/send/', data=data, headers=headers, timeout=10)
            if res.status_code == 200:
                text = res.text.replace('for (;;);', '')
                try:
                    result = json.loads(text)
                    if 'error' in result:
                        return False, result.get('errorDescription', 'Loi khong xac đinh')
                except:
                    pass
                return True, None
            else:
                return False, f"Ma trang thai: {res.status_code}"
        except Exception as e:
            return False, str(e)

def main():
    try:
        clear()
        banner()
        cookies = []

        print("[*] Nhap cookie (go 'done' đe ket thuc):")
        count = 1
        while True:
            cookie = input(f"  [+] Cookie {count}: ").strip()
            if cookie.lower() == "done":
                break
            cookies.append((cookie, f"bo{count}"))
            count += 1

        if not cookies:
            raise Exception("Chua nhap cookie nao.")

        recipients = input("[+] Nhap cac ID box, cach nhau boi dau phay (,): ").strip()
        recipient_ids = [rid.strip() for rid in recipients.split(",") if rid.strip()]
        if not recipient_ids:
            raise Exception("Chua nhap ID box nao.")

        delay = float(input("[+] Nhap delay giua moi lan gui (giay): "))
        file_path = input("[+] Nhap ten file ngon me may vao (VD: message.txt): ").strip()

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                full_message = file.read().strip()
            if not full_message:
                raise Exception("Noi dung file rong.")
        except Exception as e:
            print(f"[!] Loi đoc file: {e}")
            write_log(f"Loi đoc file: {e}")
            return

        print("\n[*] Bat đau gui tin nhan lien tuc...\n")

        loop_count = 0
        while True:
            for cookie, name in cookies:
                try:
                    messenger = Kem(cookie, name)
                except Exception as e:
                    err = f"{name} loi khoi tao: {e}"
                    print(f"[×] {err}")
                    write_log(err)
                    continue

                for rid in recipient_ids:
                    print(f"Le Dat Thanh ( delay {delay} )")
                    sleep(delay)

                    ok, err = messenger.send_message(rid, full_message)
                    if ok:
                        log = f"{name} gui thanh cong đen {rid}"
                    else:
                        log = f"{name} loi gui đen {rid}: {err}"
                    print(log)
                    write_log(log)

                    gc.collect()

                del messenger
                gc.collect()
                clear()

            loop_count += 1
            if loop_count % 5 == 0:
                log_memory_usage()
            time.sleep(1)  # nghi giua cac vong đe nhe CPU

    except Exception as e:
        print(f"[!] Loi chinh: {e}")
        write_log(f"Loi chinh: {e}")

if __name__ == "__main__":
    main()