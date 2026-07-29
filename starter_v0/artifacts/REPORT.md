# Day 04 Lab v2 Report — Research Agent
# Nguyễn Thế Anh - 2A202601791

> File này gồm 2 phần, deadline khác nhau:
> - **PHẦN A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào. Xong trước 11:30 để làm tài liệu phụ trợ khi demo.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ (v0–v3, failure, eval, chat) dựa trên log thật. Có thể hoàn thiện sau buổi debate để nộp bài.

## Team

- Team: Nhóm G33
- Members: Nguyễn Thế Anh - 2A202601791
- Provider/model: OpenRouter / openai/gpt-4o-mini

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research agent: nhận câu hỏi nghiên cứu, tự động chọn tool phù hợp (tìm kiếm web, tra cứu tweet, đọc URL, tóm tắt nội dung), chạy tool thật, tổng hợp kết quả thành bản tóm tắt có trích dẫn nguồn. Agent có cơ chế xác nhận trước khi thực hiện hành động nhạy cảm (gửi tin nhắn) và hỏi lại khi thiếu thông tin.

**Link dùng thử (truy cập được trong showdown):**

> URL: http://localhost:8501 (chạy local) hoặc public Cloudflare Tunnel link.

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại người dùng khi thiếu thông tin hoặc cần xác nhận trước hành động nhạy cảm | không |
| timeline | Lấy tweet gần đây của một tài khoản Twitter | không |
| social_search | Tìm tweet theo từ khóa trên Twitter | không |
| lookup | Tìm kiếm thông tin trên web | không |
| fetch | Đọc nội dung từ một URL | không |
| format | Trình bày danh sách item thành markdown digest | không |
| summarize | Tóm tắt danh sách item thành markdown ngắn gọn (brief/bullet/numbered) | **có — tool mới** |
| send | Gửi tin nhắn lên Telegram (cần xác nhận trước) | không |

## A3. Câu hỏi mẫu để thử

1. "Tin AI hôm nay có gì nổi bật?" → agent tìm tin web, tóm tắt kết quả
2. "Tweet mới nhất của Sam Altman là gì?" → agent map tên thành handle sama, lấy timeline
3. "Mọi người đang bàn gì về GPT-5 trên Twitter?" → agent tìm tweet theo chủ đề
4. "Tóm tắt bài này giúp mình: https://openai.com/blog/gpt-5" → agent đọc URL và tóm tắt
5. "Đăng bản tin này lên Telegram giúp mình" → agent hỏi xác nhận trước khi gửi

## A4. Kịch bản demo đã rehearse

| Scenario | Tool trace cần thấy | Câu chuyện cải thiện version | Fallback run/transcript |
|---|---|---|---|
| Scenario 1: "Đăng bản tin này lên Telegram giúp mình" | v0: gọi `send` trực tiếp (FAIL, wrong_boundary) → v1: gọi `clarify` với yes_no trước (PASS) | Sửa boundary rule trong system_prompt.md: yêu cầu xác nhận trước khi gửi | runs/v0_B_base_openrouter_*.json, runs/v1_B_base_openrouter_*.json |
| Scenario 2: "Tóm tắt giúp mình các bài tin AI mới nhất" | v0: gọi `format` → v1: gọi `summarize` (tool mới) | Thêm tool `summarize` để agent tóm tắt thay vì chỉ format | runs/v1_B_group_openrouter_*.json |
| Scenario 3: "Lấy 5 tweet mới nhất giúp mình" rồi "Của Elon Musk nhé" | v0: missing_info (không hỏi handle) → v1: clarify rồi map elonmusk | Cải thiện multi-turn handling | transcripts/*.transcript.json |

---

# PHẦN B — Chi tiết / Bằng chứng

> Điều kiện metric hợp lệ: `provider_error_cases` phải bằng `0`; `measured_cases` phải bằng `total_cases`; và bất kỳ `tool_results` nào có error đều phải được review thủ công vì routing PASS không chứng minh tool execution đã đúng.

## B1. Version evidence

Fill from `artifacts/version_log.csv` and `runs/*.json`.

| Version | Prompt/tool change | Hypothesis | Metric name | Before | After | Run File |
|---|---|---|---|---:|---:|---|
| v0 | baseline |  |  |  |  |  |
| v1 |  |  |  |  |  |  |
| v2 |  |  |  |  |  |  |
| v3 |  |  |  |  |  |  |

## B2. Failure analysis

Use actual failures from `results[*].result.failures`.

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
|  |  |  |  |  |

## B3. Team eval cases

List the 10 cases added to `data/eval_group.json`:

- 5 single-turn
- 5 multi-turn

This section is for the mandatory team-authored eval set. Optional built-ins do
not belong here.

File template để trống có chủ đích; nhóm phải tự thiết kế đủ 10 case.

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
|  |  |  |  |

## B4. Live chat evidence

Use `transcripts/*.transcript.json`.

| Scenario/Turn | Version | Tool Calls + Args | Transcript/Run | Outcome |
|---|---|---|---|---|
|  |  |  |  |  |

## B5. Tool capability evidence

Phân loại rõ tool mới bắt buộc, optional built-in và tool đủ điều kiện bonus. Chỉ ghi Telegram/PDF nếu nhóm thực sự dùng; base report không cần chúng.

UI is core deliverable, not bonus. Do not list it here.

| Category | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| Must-have: tool mới đầu tiên |  |  |  |
| Optional built-in |  |  |  |
| Bonus: tool mới thứ 4 trở đi |  |  |  |

## B6. Reflection

- Which fixes belonged in `system_prompt.md`?
- Which fixes belonged in `tools.yaml`?
- Which failure needed manual review instead of automatic grading?
- What would you improve next?
