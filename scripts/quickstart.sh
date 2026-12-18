#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="371"
SKILL_SLUG="hpe-clinical-intake-triage-workflow"
REPO_URL="https://github.com/vbc-official/hpe-clinical-intake-triage-workflow.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Lưu lượng & Khung giờ khám" "Số lượt bệnh nhân trung bình/ngày, giờ cao điểm, số lượng bác sĩ và phòng khám hoạt động song song."
  printf '  - %s: %s\n' "Thời gian khám trung bình (Service Time)" "Thời lượng trung bình cho 1 ca khám mới, tái khám, siêu âm/xét nghiệm hoặc làm thủ thuật."
  printf '  - %s: %s\n' "Kênh đặt lịch & Phần mềm HIS" "Các kênh tiếp nhận lịch hẹn hiện có và tính năng hàng đợi (Queue Management) trên phần mềm HIS."
  printf '  - %s: %s\n' "Danh mục nhóm đối tượng ưu tiên" "Quy định ưu tiên của phòng khám (cấp cứu, trẻ nhỏ, phụ nữ mang thai, người cao tuổi, người khuyết tật)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Lưu đồ quy trình Tiếp đón - Phân luồng (Triage) - Khám - Cận lâm sàng - Check-out chuẩn phòng khám."
  printf '%s\n' "2. [ ] Bảng danh mục Dấu hiệu cảnh báo đỏ (Red Flags) dán tại quầy lễ tân cho nhân sự tiếp đón."
  printf '%s\n' "3. [ ] Kịch bản tin nhắn đặt lịch và nhắc lịch tự động (24h & 2h trước khám) giảm No-show."
  printf '%s\n' "4. [ ] Bảng theo dõi các chỉ số vận hành: Thời gian chờ trung bình, Tỷ lệ No-show và Công suất phòng khám."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
