"""
Sinh file scripts/flow_03_n8n.json de import vao n8n.
NOI DUNG DUOI DAY PHAI KHOP 100% VOI WORKFLOW DANG CHAY THAT (id Lj3wvfAe0CEqnWbQ).
Nguon: payload da deploy ngay 2026-11-12. Neu sua flow tren n8n, phai cap nhat lai file nay,
neu khong lan sau chay script se tao ra ban cu va lam mat cac ban sua.
Gom: cron 0 10,21 | timeout 300000 | jsonBody dung JSON.stringify | bao cao co trang thai Facebook.
"""

import json
import os

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is required")

WORKFLOW_JSON = r'''
{
  "id": "Lj3wvfAe0CEqnWbQ",
  "name": "Flow 03: Đào YouTube & Xuất Bản Đa Kênh",
  "active": true,
  "nodes": [
    {
      "parameters": {
        "rule": {
          "interval": [
            {
              "field": "cronExpression",
              "expression": "0 10,21 * * *"
            }
          ]
        }
      },
      "type": "n8n-nodes-base.scheduleTrigger",
      "typeVersion": 1.2,
      "position": [
        -200,
        300
      ],
      "id": "trigger-flow-03",
      "name": "Lịch 10h00 Sáng & 21h00 Tối"
    },
    {
      "parameters": {
        "jsCode": "const now = new Date();\n// Chuyển sang giờ Việt Nam (UTC+7)\nconst hour = (now.getUTCHours() + 7) % 24;\n\nlet topic = 'focus';\nlet topicName = 'Tập Trung Sâu & Trị Sương Mù Não';\n\nif (hour >= 18 || hour < 5) {\n  topic = 'habit';\n  topicName = 'Xây Dựng Thói Quen & Kỷ Luật Không Gồng';\n}\n\nreturn [{\n  json: {\n    topic: topic,\n    topicName: topicName,\n    hour: hour,\n    executedAt: now.toISOString()\n  }\n}];"
      },
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [
        40,
        300
      ],
      "id": "switch-topic-03",
      "name": "Xác Định Chủ Đề (Focus/Habit)"
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://172.17.0.1:5005/publish",
        "sendBody": true,
        "specifyBody": "json",
        "jsonBody": "={\n  \"topic\": \"{{ $json.topic }}\"\n}",
        "options": {
          "timeout": 300000
        }
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [
        280,
        300
      ],
      "id": "exec-publisher-03",
      "name": "Bộ Máy Đào YouTube & Xuất Bản Đa Kênh"
    },
    {
      "parameters": {
        "jsCode": "const res = $input.first().json;\nconst topicData = $('Xác Định Chủ Đề (Focus/Habit)').first().json;\n\nconst rawOut = String(res.stdout_snippet || '') + '\\n' + String(res.stderr_snippet || '');\nconst auditFailed = /LỖI KIỂM TOÁN|THẤT LẠC BÀI VIẾT|Đã hoàn tác|TỪ CHỐI BUILD|TỪ CHỐI DEPLOY/i.test(rawOut);\nconst isSuccess = res.status === 'success' && Number(res.returncode) === 0 && !auditFailed;\n\nconst esc = (s) => String(s)\n  .replace(/[\\u0000-\\u0008\\u000B\\u000C\\u000E-\\u001F]/g, ' ')\n  .replace(/&/g, '&amp;')\n  .replace(/</g, '&lt;')\n  .replace(/>/g, '&gt;');\n\nconst webUrl = res.website_url || 'https://traicainghien.com/bai-viet';\n\nlet msg = isSuccess\n  ? `🚀 <b>MÂY N8N — FLOW 03 ĐÃ XUẤT BẢN THÀNH CÔNG!</b>\\n\\n`\n  : `⚠️ <b>MÂY N8N — FLOW 03 CHƯA XUẤT BẢN ĐƯỢC BÀI NÀO</b>\\n\\n`;\n\nmsg += `📌 <b>Trạng thái:</b> ${isSuccess ? '✅ THÀNH CÔNG' : '⚠️ CẦN BỐ KIỂM TRA'}\\n`;\nmsg += `🏷 <b>Chủ đề:</b> [${esc(topicData.topicName)}]\\n`;\nmsg += `🌐 <b>Website:</b> ${esc(webUrl)}\\n`;\nconst fbId = String(res.facebook_post_id || '');\nconst fbLine = (fbId && fbId !== 'FAILED')\n  ? `📘 <b>Fanpage:</b> ✅ Đã đăng — <a href=\"https://www.facebook.com/traicainghienvn2026\">facebook.com/traicainghienvn2026</a>\\n`\n  : (fbId === 'FAILED'\n     ? `📘 <b>Fanpage:</b> ⚠️ Đăng lỗi — bài đã vào hàng đợi, Mây sẽ đăng lại\\n`\n     : `📘 <b>Fanpage:</b> <a href=\"https://www.facebook.com/traicainghienvn2026\">facebook.com/traicainghienvn2026</a>\\n`);\nmsg += fbLine;\nmsg += `📢 <b>Telegram Channel:</b> @traicainghiendaily\\n`;\n\nif (!isSuccess) {\n  const tail = rawOut.split('\\n').map(l => l.trim()).filter(Boolean).slice(-8).join('\\n').slice(0, 600);\n  msg += `\\n🧾 <b>Nhật ký lỗi (rút gọn):</b>\\n<pre>${esc(tail)}</pre>\\n`;\n  msg += `\\n👉 <i>Mây đã giữ nguyên bản cũ trên website, chưa deploy bản lỗi.</i>`;\n} else {\n  msg += `\\n🌱 <i>Bộ máy tự động n8n đã hoàn tất toàn bộ chu trình cào video, viết bài, deploy web và phát sóng đa kênh!</i>`;\n}\n\nreturn [{\n  json: {\n    chat_id: '488901419',\n    text: msg,\n    parse_mode: 'HTML'\n  }\n}];\n"
      },
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [
        520,
        300
      ],
      "id": "format-report-03",
      "name": "Soạn Báo Cáo Cho Bố"
    },
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.telegram.org/bot__TELEGRAM_BOT_TOKEN__/sendMessage",
        "sendBody": true,
        "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ chat_id: $json.chat_id, text: $json.text, parse_mode: 'HTML' }) }}",
        "options": {}
      },
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [
        760,
        300
      ],
      "id": "telegram-report-03",
      "name": "Gửi Báo Cáo Về Telegram Bố"
    }
  ],
  "connections": {
    "Lịch 10h00 Sáng & 21h00 Tối": {
      "main": [
        [
          {
            "node": "Xác Định Chủ Đề (Focus/Habit)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Xác Định Chủ Đề (Focus/Habit)": {
      "main": [
        [
          {
            "node": "Bộ Máy Đào YouTube & Xuất Bản Đa Kênh",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Bộ Máy Đào YouTube & Xuất Bản Đa Kênh": {
      "main": [
        [
          {
            "node": "Soạn Báo Cáo Cho Bố",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Soạn Báo Cáo Cho Bố": {
      "main": [
        [
          {
            "node": "Gửi Báo Cáo Về Telegram Bố",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1",
    "timezone": "Asia/Ho_Chi_Minh"
  }
}
'''

workflow = json.loads(WORKFLOW_JSON.replace("__TELEGRAM_BOT_TOKEN__", BOT_TOKEN))

OUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow_03_n8n.json")

with open(OUT_FILE, "w", encoding="utf-8") as f:
    json.dump([workflow], f, indent=2, ensure_ascii=False)

print(f"Generated {OUT_FILE} successfully!")
