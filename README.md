# Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám

> **Nhóm chuyên môn:** Y tế, Dược, Mỹ phẩm, TPCN & Giáo dục | **Kho độc lập:** `vbc-official/hpe-clinical-intake-triage-workflow` | **Giấy phép:** MIT

Thiết kế quy trình đặt lịch hẹn đa kênh, tiếp đón tại quầy, sàng lọc phân luồng (Triage) phát hiện ca cấp cứu và điều phối hàng đợi giúp giảm thời gian chờ và nâng cao trải nghiệm người bệnh tại phòng khám.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Phòng khám thường xuyên bị ùn tắc vào giờ cao điểm buổi sáng, bệnh nhân phàn nàn chờ đợi lâu hoặc nhầm lẫn thứ tự khám.
- Cần chuẩn hóa quy trình sàng lọc ban đầu (Triage) tại quầy tiếp đón để phát hiện sớm ca bệnh nặng/cấp cứu hoặc bệnh truyền nhiễm cần cách ly.
- Phòng khám triển khai hệ thống đặt lịch hẹn trước (qua Tổng đài, Zalo OA, Web) nhưng tỷ lệ khách hủy hẹn không báo (No-show) cao.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `hpe-clinical-intake-triage-workflow` để thực hiện: Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Bộ Tiêu chí chất lượng bệnh viện/phòng khám Việt Nam (Quyết định 6858/QĐ-BYT - Phần A: Hướng đến người bệnh về quy trình tiếp đón và giảm thời gian chờ).
- Quy định về cấp cứu, phân loại người bệnh (Triage) và kiểm soát lây nhiễm đường hô hấp tại cơ sở khám bệnh, chữa bệnh.
- Thông lệ quản trị vận hành phòng khám ngoại trú (Outpatient Flow Management).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Lưu lượng & Khung giờ khám** | Số lượt bệnh nhân trung bình/ngày, giờ cao điểm, số lượng bác sĩ và phòng khám hoạt động song song. |
| **Thời gian khám trung bình (Service Time)** | Thời lượng trung bình cho 1 ca khám mới, tái khám, siêu âm/xét nghiệm hoặc làm thủ thuật. |
| **Kênh đặt lịch & Phần mềm HIS** | Các kênh tiếp nhận lịch hẹn hiện có và tính năng hàng đợi (Queue Management) trên phần mềm HIS. |
| **Danh mục nhóm đối tượng ưu tiên** | Quy định ưu tiên của phòng khám (cấp cứu, trẻ nhỏ, phụ nữ mang thai, người cao tuổi, người khuyết tật). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Lưu lượng & Khung giờ khám": "<Số lượt bệnh nhân trung bình/ngày, giờ cao điểm,>",
  "Thời gian khám trung bình (Service Time)": "<Thời lượng trung bình cho 1 ca khám mới, tái khá>",
  "Kênh đặt lịch & Phần mềm HIS": "<Các kênh tiếp nhận lịch hẹn hiện có và tính năng>",
  "Danh mục nhóm đối tượng ưu tiên": "<Quy định ưu tiên của phòng khám (cấp cứu, trẻ nh>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Chuẩn hóa đặt lịch hẹn theo khung giờ (Time-slot) và Giảm No-show
  - Chia lịch khám bác sĩ thành các khung giờ thực tế (ví dụ 15-20 phút/ca khám mới, 10 phút/ca tái khám), giữ lại 15-20% slot đệm cho ca phát sinh/cấp cứu.
  - Gửi tin nhắn nhắc lịch tự động (ZNS/SMS) trước 24 giờ và 2 giờ kèm nút Xác nhận/Đổi lịch nhanh để giảm tỷ lệ No-show xuống dưới 10%.

### Bước 2: Thực hiện Sàng lọc nhanh (Triage) ngay tại cửa tiếp đón
  - Lễ tân/Điều dưỡng tiếp đón quan sát nhanh dấu hiệu cảnh báo đỏ (Red Flags): khó thở, đau ngực, sốt cao co giật, chảy máu nhiều, ngất -> Chuyển ngay vào phòng cấp cứu không cần chờ làm thủ tục hành chính.
  - Phát khẩu trang và phân luồng riêng ngay lập tức đối với bệnh nhân có triệu chứng ho, sốt, nghi ngờ bệnh truyền nhiễm cấp tính.

### Bước 3: Phân nhóm hàng đợi thông minh và Minh bạch thời gian chờ
  - Tách riêng luồng tiếp nhận: Luồng 1 (Đã đặt lịch trước - Check-in nhanh) | Luồng 2 (Khách vãng lai Walk-in) | Luồng 3 (Ưu tiên theo quy định).
  - Hiển thị màn hình số thứ tự công khai và thông báo ước lượng thời gian chờ thực tế (ví dụ: 'Còn khoảng 15 phút') nếu bác sĩ đang xử lý ca phức tạp.

### Bước 4: Điều phối luồng Cận lâm sàng (Xét nghiệm - Chẩn đoán hình ảnh)
  - Hướng dẫn rõ sơ đồ đường đi (vạch màu chỉ dẫn hoặc nhân viên điều phối) từ phòng khám sang khu xét nghiệm/X-quang.
  - Cấu hình phần mềm HIS tự động đẩy kết quả xét nghiệm về phòng bác sĩ và ưu tiên gọi lại bệnh nhân vào đọc kết quả mà không phải xếp hàng lại từ đầu.

### Bước 5: Hoàn tất thanh toán, dặn dò và đặt lịch tái khám (Check-out)
  - Tích hợp thanh toán không tiền mặt (QR Code/Thẻ) tại quầy thu ngân/nhà thuốc; giao đầy đủ đơn thuốc, phiếu hẹn tái khám và hướng dẫn dấu hiệu cần quay lại khám ngay.
  - Đo lường Thời gian chờ trung bình (Wait Time) hàng tuần để điều chỉnh lịch trực bác sĩ vào các khung giờ cao điểm.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Tỷ lệ No-show = (Số ca đặt lịch nhưng không đến và không báo hủy / Tổng số ca đặt lịch) x 100% (Ngưỡng mục tiêu <= 10%).
- Quy tắc phân bổ công suất đặt lịch: Tối đa 80% số slot mở đặt trước + 20% slot dự phòng (Buffer) cho ca phát sinh, cấp cứu hoặc ca khám kéo dài.
- Nguyên tắc Ưu tiên Cấp cứu (Life-saving First): Mọi ca có dấu hiệu Red Flag bỏ qua toàn bộ bước lấy số và thu phí tạm ứng, xử trí cấp cứu trước.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Nhận đặt lịch quá dày (ví dụ 5 phút/bệnh nhân) khiến lịch vỡ liên tục từ 9 giờ sáng và cả khách đặt hẹn lẫn khách vãng lai đều phải chờ 1-2 tiếng.
- [!] Để bệnh nhân sau khi đi xét nghiệm máu/siêu âm quay lại phòng khám phải bốc số chờ lại từ đầu như người mới đến.
- [!] Nhân viên lễ tân chỉ ngồi thu tiền mà không được đào tạo nhận biết dấu hiệu cấp cứu (Red Flags) của bệnh nhân.

### Checklist đầu ra bắt buộc
- [ ] Lưu đồ quy trình Tiếp đón - Phân luồng (Triage) - Khám - Cận lâm sàng - Check-out chuẩn phòng khám.
- [ ] Bảng danh mục Dấu hiệu cảnh báo đỏ (Red Flags) dán tại quầy lễ tân cho nhân sự tiếp đón.
- [ ] Kịch bản tin nhắn đặt lịch và nhắc lịch tự động (24h & 2h trước khám) giảm No-show.
- [ ] Bảng theo dõi các chỉ số vận hành: Thời gian chờ trung bình, Tỷ lệ No-show và Công suất phòng khám.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/hpe-clinical-intake-triage-workflow.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\hpe-clinical-intake-triage-workflow` (Windows) hoặc `~/.gemini/config/plugins/hpe-clinical-intake-triage-workflow` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/hpe-clinical-intake-triage-workflow/` vào `.agents/skills/hpe-clinical-intake-triage-workflow` hoặc `.claude/skills/hpe-clinical-intake-triage-workflow`.

### Cấu trúc tệp trong Repository
```text
hpe-clinical-intake-triage-workflow/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/hpe-clinical-intake-triage-workflow/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
