"""
Phần 1. Phát hiện lỗi
Sinh viên phải chỉ ra tối thiểu năm lỗi:

Cách lấy phần mở rộng file.
-> extension = document.filename.split(".")[1]
baitap.pdf.exe → lấy pdf, nên có thể xử lý sai.
README → không có dấu . nên có thể gây IndexError

Không tạo thư mục lưu trữ.
-> UPLOAD_FOLDER = "storage/documents"
không tạo thư mục.
Nếu storage/documents chưa tồn tại, đoạn:
with open(file_path, "wb") as output_file:
có thể gây lỗi.

Không kiểm tra file rỗng.
-> File có kích thước:
0 byte
vẫn được ghi xuống server.
Cần kiểm tra:
if len(content) == 0:

Không kiểm tra kích thước file.
-> Yêu cầu file không được vượt quá 10 MB, nhưng code hiện tại đọc và lưu trực tiếp:
content = await document.read()
Không có kiểm tra kích thước.

Không chuẩn hóa mã môn học.
-> course_code = course_code.upper()

Không kiểm tra loại tài liệu.
-> Các loại hợp lệ chỉ gồm:
lecture
assignment
reference
Nhưng code cũ không kiểm tra document_type.

Nguy cơ ghi đè file.
-> file_path = os.path.join(
    UPLOAD_FOLDER,
    document.filename,
)
Nếu hai người upload:
baitap.pdf
baitap.pdf
file sau có thể ghi đè file trước.
Cần tạo tên file mới.

Nguy cơ sử dụng tên file không an toàn.
"""

import os
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, File, Form, UploadFile, HTTPException, status
app = FastAPI()

UPLOAD_FOLDER = Path("storage/documents")

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    if not title.strip():
        raise HTTPException(
            status_code=400,
            detail="Title is required"
        )

    course_code = course_code.upper()

    if document_type not in ["lecture", "assignment", "reference"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid document type"
        )

    extension = Path(document.filename).suffix.lower()

    if extension not in [".pdf", ".doc", ".docx", ".ppt", ".pptx"]:
        raise HTTPException(
            status_code=400,
            detail="File type is not allowed"
        )

    content = await document.read()

    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="File is empty"
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File is too large"
        )

    original_filename = document.filename

    saved_filename = f"{uuid4()}{extension}"

    file_path = UPLOAD_FOLDER / saved_filename

    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title.strip(),
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "saved_filename": saved_filename,
            "file_path": str(file_path),
        },
    }
