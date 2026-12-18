#!/usr/bin/env python3
"""Python runner and input validator for hpe-clinical-intake-triage-workflow."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "371",
  "slug": "hpe-clinical-intake-triage-workflow",
  "title": "Chuẩn hóa quy trình tiếp đón, phân luồng bệnh nhân và đặt lịch phòng khám",
  "description": "Thiết kế quy trình đặt lịch hẹn đa kênh, tiếp đón tại quầy, sàng lọc phân luồng (Triage) phát hiện ca cấp cứu và điều phối hàng đợi giúp giảm thời gian chờ và nâng cao trải nghiệm người bệnh tại phòng khám.",
  "category": "Y tế, Dược, Mỹ phẩm, TPCN & Giáo dục",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Lưu lượng & Khung giờ khám",
      "detail": "Số lượt bệnh nhân trung bình/ngày, giờ cao điểm, số lượng bác sĩ và phòng khám hoạt động song song."
    },
    {
      "field": "Thời gian khám trung bình (Service Time)",
      "detail": "Thời lượng trung bình cho 1 ca khám mới, tái khám, siêu âm/xét nghiệm hoặc làm thủ thuật."
    },
    {
      "field": "Kênh đặt lịch & Phần mềm HIS",
      "detail": "Các kênh tiếp nhận lịch hẹn hiện có và tính năng hàng đợi (Queue Management) trên phần mềm HIS."
    },
    {
      "field": "Danh mục nhóm đối tượng ưu tiên",
      "detail": "Quy định ưu tiên của phòng khám (cấp cứu, trẻ nhỏ, phụ nữ mang thai, người cao tuổi, người khuyết tật)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn hóa đặt lịch hẹn theo khung giờ (Time-slot) và Giảm No-show",
      "actions": [
        "Chia lịch khám bác sĩ thành các khung giờ thực tế (ví dụ 15-20 phút/ca khám mới, 10 phút/ca tái khám), giữ lại 15-20% slot đệm cho ca phát sinh/cấp cứu.",
        "Gửi tin nhắn nhắc lịch tự động (ZNS/SMS) trước 24 giờ và 2 giờ kèm nút Xác nhận/Đổi lịch nhanh để giảm tỷ lệ No-show xuống dưới 10%."
      ]
    },
    {
      "stepTitle": "Thực hiện Sàng lọc nhanh (Triage) ngay tại cửa tiếp đón",
      "actions": [
        "Lễ tân/Điều dưỡng tiếp đón quan sát nhanh dấu hiệu cảnh báo đỏ (Red Flags): khó thở, đau ngực, sốt cao co giật, chảy máu nhiều, ngất -> Chuyển ngay vào phòng cấp cứu không cần chờ làm thủ tục hành chính.",
        "Phát khẩu trang và phân luồng riêng ngay lập tức đối với bệnh nhân có triệu chứng ho, sốt, nghi ngờ bệnh truyền nhiễm cấp tính."
      ]
    },
    {
      "stepTitle": "Phân nhóm hàng đợi thông minh và Minh bạch thời gian chờ",
      "actions": [
        "Tách riêng luồng tiếp nhận: Luồng 1 (Đã đặt lịch trước - Check-in nhanh) | Luồng 2 (Khách vãng lai Walk-in) | Luồng 3 (Ưu tiên theo quy định).",
        "Hiển thị màn hình số thứ tự công khai và thông báo ước lượng thời gian chờ thực tế (ví dụ: 'Còn khoảng 15 phút') nếu bác sĩ đang xử lý ca phức tạp."
      ]
    },
    {
      "stepTitle": "Điều phối luồng Cận lâm sàng (Xét nghiệm - Chẩn đoán hình ảnh)",
      "actions": [
        "Hướng dẫn rõ sơ đồ đường đi (vạch màu chỉ dẫn hoặc nhân viên điều phối) từ phòng khám sang khu xét nghiệm/X-quang.",
        "Cấu hình phần mềm HIS tự động đẩy kết quả xét nghiệm về phòng bác sĩ và ưu tiên gọi lại bệnh nhân vào đọc kết quả mà không phải xếp hàng lại từ đầu."
      ]
    },
    {
      "stepTitle": "Hoàn tất thanh toán, dặn dò và đặt lịch tái khám (Check-out)",
      "actions": [
        "Tích hợp thanh toán không tiền mặt (QR Code/Thẻ) tại quầy thu ngân/nhà thuốc; giao đầy đủ đơn thuốc, phiếu hẹn tái khám và hướng dẫn dấu hiệu cần quay lại khám ngay.",
        "Đo lường Thời gian chờ trung bình (Wait Time) hàng tuần để điều chỉnh lịch trực bác sĩ vào các khung giờ cao điểm."
      ]
    }
  ],
  "rules": [
    "Tỷ lệ No-show = (Số ca đặt lịch nhưng không đến và không báo hủy / Tổng số ca đặt lịch) x 100% (Ngưỡng mục tiêu <= 10%).",
    "Quy tắc phân bổ công suất đặt lịch: Tối đa 80% số slot mở đặt trước + 20% slot dự phòng (Buffer) cho ca phát sinh, cấp cứu hoặc ca khám kéo dài.",
    "Nguyên tắc Ưu tiên Cấp cứu (Life-saving First): Mọi ca có dấu hiệu Red Flag bỏ qua toàn bộ bước lấy số và thu phí tạm ứng, xử trí cấp cứu trước."
  ],
  "pitfalls": [
    "Nhận đặt lịch quá dày (ví dụ 5 phút/bệnh nhân) khiến lịch vỡ liên tục từ 9 giờ sáng và cả khách đặt hẹn lẫn khách vãng lai đều phải chờ 1-2 tiếng.",
    "Để bệnh nhân sau khi đi xét nghiệm máu/siêu âm quay lại phòng khám phải bốc số chờ lại từ đầu như người mới đến.",
    "Nhân viên lễ tân chỉ ngồi thu tiền mà không được đào tạo nhận biết dấu hiệu cấp cứu (Red Flags) của bệnh nhân."
  ],
  "checklist": [
    "Lưu đồ quy trình Tiếp đón - Phân luồng (Triage) - Khám - Cận lâm sàng - Check-out chuẩn phòng khám.",
    "Bảng danh mục Dấu hiệu cảnh báo đỏ (Red Flags) dán tại quầy lễ tân cho nhân sự tiếp đón.",
    "Kịch bản tin nhắn đặt lịch và nhắc lịch tự động (24h & 2h trước khám) giảm No-show.",
    "Bảng theo dõi các chỉ số vận hành: Thời gian chờ trung bình, Tỷ lệ No-show và Công suất phòng khám."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
