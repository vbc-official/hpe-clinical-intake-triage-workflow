import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
