# Bộ sub agent vẽ hồ sơ thẩm định PCCC

- `.claude/agents/pccc-*.md`: agent theo từng hệ. `.claude/skills/ve-ho-so-pccc/`: điều phối và quy ước chung.
- `pccc_ve/`: thư viện vẽ DXF (ezdxf). `mau/`: công trình hư cấu và hai script ví dụ. `ho-so/`: hồ sơ thật, đã chặn khỏi git vì repo công khai; phiên cloud mất file chưa gửi ra ngoài, nên gửi DXF, PDF cho người dùng trước khi kết thúc.
- Kiểm sau khi sửa thư viện: `python -m pytest -q -n auto tests`, rồi xuất ảnh hai ví dụ và xem.
- Trị số tiêu chuẩn chỉ nằm ở `pccc_ve/tieu-chuan.json` hoặc `tieu_chuan` của dự án. Không đổi `trang_thai` sang `da_doi_chieu` khi chưa mở bản gốc và ghi trang, trích nguyên văn.
- Trả lời, ghi chú, tên hàm bằng tiếng Việt.
