"""
Publisher Bridge Service for n8n (Trại Cai Nghiện)
Runs locally on VPS host, listening on port 5005.
Receives webhook from n8n to execute python dispatchers and returns clean JSON.
Includes Multi-Tier Auto-Retry Engine for network timeout resilience.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import subprocess
import urllib.parse
import urllib.request
import os
import sys
import time

PORT = 5005
BIND_HOST = "0.0.0.0"
NON_RETRYABLE_MARKERS = (
    "permission",
    "access denied",
    "invalid oauth",
    "can_post=false",
    "unauthorized",
    "forbidden",
    "kho tranh zen da can",
    "kho tranh zen đã cạn",
    "khong con anh cinematic",
    "không còn ảnh cinematic",
)


def send_flow03_report(body):
    """Send the Flow 03 report with the server-side Telegram secret."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        return {"ok": False, "error": "TELEGRAM_BOT_TOKEN is not configured"}, 500

    chat_id = str(body.get("chat_id", "")).strip()
    allowed_chat_ids = {
        value.strip()
        for value in (
            os.environ.get("TELEGRAM_ADMIN_CHAT_ID", ""),
            os.environ.get("TELEGRAM_HDQT_GROUP_ID", ""),
        )
        if value.strip()
    }
    if not chat_id or chat_id not in allowed_chat_ids:
        return {"ok": False, "error": "chat_id is not an allowed project report destination"}, 403

    payload = {
        "chat_id": chat_id,
        "text": str(body.get("text", ""))[:4096],
        "parse_mode": "HTML",
    }
    topic_id = str(body.get("message_thread_id", "")).strip()
    if topic_id.isdigit():
        payload["message_thread_id"] = int(topic_id)

    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "TraiCaiNghienPublisher/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            telegram_response = json.loads(response.read().decode("utf-8"))
        return telegram_response, 200 if telegram_response.get("ok") else 502
    except Exception as exc:
        return {"ok": False, "error": str(exc)}, 502


def run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=180, max_retries=3, delay=10):
    """
    Thực thi tiến trình với cơ chế tự động thử lại nhiều lần nếu gặp sự cố mạng hoặc lỗi tạm thời.
    """
    last_proc = None
    for attempt in range(1, max_retries + 1):
        try:
            print(f"[Bridge Engine] Chạy lệnh (lần {attempt}/{max_retries}): {' '.join(cmd)}", flush=True)
            proc = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            if proc.returncode == 0:
                print(f"[Bridge Engine] ✅ Lệnh thành công ở lần thử {attempt}!", flush=True)
                return proc
            
            last_proc = proc
            print(f"[Bridge Engine] ⚠️ Lệnh kết thúc với returncode={proc.returncode} (lần {attempt}/{max_retries}).", flush=True)
            if proc.stderr:
                print(f"[Bridge Engine] STDERR: {proc.stderr[-1200:]}", flush=True)
            elif proc.stdout:
                print(f"[Bridge Engine] STDOUT: {proc.stdout[-1200:]}", flush=True)
            if attempt < max_retries and is_retryable_failure(proc):
                print(f"[Bridge Engine] ⏳ Chờ {delay} giây trước khi thử lại...", flush=True)
                time.sleep(delay)
            elif attempt < max_retries:
                print("[Bridge Engine] ⛔ Lỗi cố định, dừng retry để tránh lặp tác vụ.", flush=True)
        except Exception as e:
            print(f"[Bridge Engine] ❌ Ngoại lệ thực thi (lần {attempt}/{max_retries}): {e}", flush=True)
            if attempt < max_retries:
                time.sleep(delay)

    return last_proc


def is_retryable_failure(proc):
    """Retry transient failures, but stop on auth/permission failures."""
    detail = f"{getattr(proc, 'stderr', '')} {getattr(proc, 'stdout', '')}".lower()
    return not any(marker in detail for marker in NON_RETRYABLE_MARKERS)


def format_process_failure(flow, proc):
    """Expose the child failure reason in logs without leaking credentials."""
    stderr = (getattr(proc, "stderr", "") or "").strip()
    stdout = (getattr(proc, "stdout", "") or "").strip()
    detail = stderr or stdout or "no child output"
    return f"{flow} failed (returncode={getattr(proc, 'returncode', 1)}): {detail[-1200:]}"


def write_json_response(handler, status_code, payload):
    """Write a response without turning a disconnected n8n client into noise."""
    try:
        handler.send_response(status_code)
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    except BrokenPipeError:
        print("[Bridge] Client disconnected before response was written.", flush=True)


class PublisherHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "service": "traicainghien-publisher-bridge"}).encode())
            return
            
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b"{}"
        
        try:
            body = json.loads(post_data.decode("utf-8")) if post_data else {}
        except:
            body = {}

        # 1. Flow 01: Bản Tin Tâm Lý Y Khoa Quốc Tế (Psychology Today) - Auto-Retry
        if parsed_url.path == "/daily-news":
            print(f"[{self.date_time_string()}] Received request for Flow 01: daily-news", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/daily_news_dispatcher.py"
            ]
            try:
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=180, max_retries=3, delay=10)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else "Không thể khởi chạy tiến trình sau các lần thử lại."
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "flow_01_daily_news",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                write_json_response(self, 200 if returncode == 0 else 500, response_data)
                return
            except Exception as e:
                write_json_response(self, 500, {"status": "error", "error": str(e)})
                return

        # Flow 03 report: keep Telegram credentials server-side, never in n8n JSON.
        elif parsed_url.path == "/flow03-report":
            response_data, status_code = send_flow03_report(body)
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
            return

        # 2. Luồng Trạm Tích Cực (Quote Động Lực Facebook 10h00, 14h30 & 21h00) - Auto-Retry
        elif parsed_url.path == "/tram-tich-cuc":
            print(f"[{self.date_time_string()}] Received request for Trạm Tích Cực quote", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/tram_tich_cuc_publisher.py"
            ]
            try:
                # This flow performs a Facebook permission preflight. A denied
                # Page token is permanent until credentials are replaced, so
                # retrying it only creates duplicate images and noisy failures.
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=120, max_retries=1, delay=8)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else ""
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "tram_tich_cuc",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                write_json_response(self, 200 if returncode == 0 else 500, response_data)
                return
            except Exception as e:
                write_json_response(self, 500, {"status": "error", "error": str(e)})
                return

        # 3. Luồng Khoa Học Hành Vi Trại Cai Nghiện (10h10 Sáng hàng ngày) - Auto-Retry
        elif parsed_url.path == "/tcn-behavior-post":
            print(f"[{self.date_time_string()}] Received request for Trại Cai Nghiện Behavior Post (10h10)", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/tcn_behavior_publisher.py"
            ]
            try:
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=180, max_retries=2, delay=10)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else ""
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "tcn_behavior_publisher",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                self.send_response(200 if returncode == 0 else 500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "error": str(e)}).encode("utf-8"))
                return

        # 4. Luồng Đào YouTube 21 Kênh & Xuất Bản Website (15h00 Chiều hàng ngày) - Auto-Retry
        elif parsed_url.path in ["/youtube-website-publish", "/publish"]:
            topic = body.get("topic", "auto")
            print(f"[{self.date_time_string()}] Received request for YouTube Website Publish (15h00), topic: {topic}", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/omnichannel_dispatcher.py",
                f"--topic={topic}"
            ]
            try:
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=360, max_retries=2, delay=15)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else ""
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "youtube_website_publish",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                self.send_response(200 if returncode == 0 else 500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "error": str(e)}).encode("utf-8"))
                return

        # 5. Luồng Dẫn Đọc Bài Viết Web - Fanpage Trại Cai Nghiện (20h30 Tối hàng ngày) - Auto-Retry
        elif parsed_url.path == "/tcn-evening-article":
            print(f"[{self.date_time_string()}] Received request for TCN Evening Article Teaser (20h30)", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/tcn_article_teaser_publisher.py"
            ]
            try:
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=180, max_retries=2, delay=10)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else ""
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "tcn_article_teaser_publisher",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                self.send_response(200 if returncode == 0 else 500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "error": str(e)}).encode("utf-8"))
                return

        # 6. Luồng Lời Nhắc Đi Ngủ Dịu Dàng (22h00 Đêm hàng ngày) - Auto-Retry
        elif parsed_url.path == "/bedtime-reminder":
            print(f"[{self.date_time_string()}] Received request for Bedtime Reminder (22h00)", flush=True)
            cmd = [
                sys.executable,
                "/root/traicainghien/scripts/bedtime_publisher.py"
            ]
            try:
                proc = run_subprocess_with_retry(cmd, cwd="/root/traicainghien", timeout=180, max_retries=2, delay=10)
                output = proc.stdout if proc else ""
                err_output = proc.stderr if proc else ""
                returncode = proc.returncode if proc else 1

                response_data = {
                    "status": "success" if returncode == 0 else "error",
                    "returncode": returncode,
                    "flow": "bedtime_reminder",
                    "stdout_snippet": output[-800:] if output else "",
                    "stderr_snippet": err_output[-400:] if err_output else ""
                }
                self.send_response(200 if returncode == 0 else 500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "error": str(e)}).encode("utf-8"))
                return

        self.send_response(404)
        self.end_headers()

def run_service():
    server_address = (BIND_HOST, PORT)
    httpd = HTTPServer(server_address, PublisherHandler)
    print(f"🚀 Publisher Bridge Service running on {BIND_HOST}:{PORT}...", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        print("Service stopped.", flush=True)

if __name__ == "__main__":
    run_service()
