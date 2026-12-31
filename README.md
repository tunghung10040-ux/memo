# Memo

**Ghi âm và tạo biên bản cuộc họp, xử lý ngay trên máy tính của bạn.**  
*Record meetings and turn them into minutes, processed locally on your computer.*

🌐 **Ngôn ngữ / Language:** [Tiếng Việt](#tiếng-việt) | [English](#english)

📥 **[Tải về phiên bản mới nhất / Download Latest](https://github.com/tunghung10040-ux/memo/releases/latest)**

<img width="1242" height="808" alt="image" src="https://github.com/user-attachments/assets/c2983609-748a-4219-8c5f-7531bfd2961b" />

<!-- Kéo ảnh chụp màn hình app vào đây khi sửa README trên GitHub -->

---

## Tiếng Việt

### Giới thiệu
Memo ghi âm cuộc họp hoặc nhận file âm thanh có sẵn, chuyển thành văn bản và tách theo người nói. Việc nhận dạng chạy offline trên máy tính Windows 10/11 (64-bit), hỗ trợ tiếng Việt, tiếng Anh và tiếng Trung.

### Tính năng nổi bật
* **Ghi âm một nút:** Nhấn giữ để ghi đoạn ngắn, bấm một lần để bật/tắt. Thu nhỏ cửa sổ sẽ hiện đồng hồ nổi để tạm dừng hoặc tiếp tục.
* **Phân biệt người nói:** Đổi tên người nói, sửa chữ, tách đoạn và nghe lại đúng câu.
* **Thiết lập cuộc họp:** Chọn ngôn ngữ, số người, ngành/chủ đề và từ riêng.
* **Xuất file:** TXT, Word, SRT và trang tóm tắt.
* **Giao diện & Ngôn ngữ:** Sáng/Tối, Tiếng Việt và Tiếng Anh.

### Hướng dẫn sử dụng
1. **Cài đặt:** Chạy `Memo_Setup.exe` (không cần quyền Admin). Nếu Windows SmartScreen hiện cảnh báo, bấm **More info** -> **Run anyway**.
2. **Tải model:** Lần mở đầu, bấm **Tải model** (khoảng 574 MB) hoặc chọn file có sẵn.
3. **Ghi hoặc nạp file:** Bấm nút ghi âm, hoặc kéo thả file mp3, m4a, wav, mp4.
4. **Tạo biên bản:** Chọn đúng ngôn ngữ và số người, rồi bấm **Tạo biên bản**.

### Lưu ý & Câu hỏi thường gặp
* **Quyền riêng tư:** Âm thanh và biên bản không được tải lên mạng. App chỉ kết nối mạng để tải model, kiểm tra cập nhật và gửi phản hồi (nội dung và ảnh do bạn chọn).
* **Tóm tắt:** Memo không tự tóm tắt. Nếu bạn dán biên bản vào một AI trên mạng, nội dung đó sẽ rời khỏi máy.
* **Tốc độ:** Thử nghiệm với file 52 phút trên laptop dùng đồ họa Intel tích hợp mất khoảng 20 phút.
* **Độ chính xác:** Luôn đọc lại tên riêng và con số trước khi gửi biên bản.
* **Dữ liệu:** Lưu tại `Documents\Memo`.

### 🛠️ Công cụ trực tuyến miễn phí khác
Khám phá thêm bộ công cụ tiện ích web miễn phí tại **[Bokkie Tools](https://tools.bokkie.workers.dev/#/)**.

### Ghi công & Bản quyền
Phát triển bởi **Bokkie**, phát hành theo giấy phép [MIT License](LICENSE). Memo sử dụng: OpenAI Whisper (model), whisper.cpp, faster-whisper, CTranslate2, sherpa-onnx, pyannote segmentation 3.0, 3D-Speaker CAM++, ONNX Runtime, PyAV/FFmpeg, pywebview, Pillow và python-docx. Mỗi thành phần giữ giấy phép riêng.

---

## English

### Overview
Memo records meetings or imports audio files, transcribes them and separates speakers. Recognition runs offline on Windows 10/11 (64-bit) and supports Vietnamese, English and Chinese.

### Key Features
* **One-button recording:** Hold for a short take, click once to toggle. Minimizing shows a floating timer to pause or resume.
* **Speaker separation:** Rename speakers, edit text, split paragraphs and replay any line.
* **Meeting setup:** Choose language, speaker count, industry/topic and your own words.
* **Export:** TXT, Word, SRT and a summary page.
* **UI & Languages:** Light/Dark themes, Vietnamese and English.

### How to Use
1. **Install:** Run `Memo_Setup.exe` (no Admin rights required). If Windows SmartScreen warns you, click **More info** -> **Run anyway**.
2. **Get the model:** On first launch, click **Download** (about 574 MB) or pick a local file.
3. **Record or import:** Press the record button, or drop an mp3, m4a, wav or mp4 file.
4. **Create minutes:** Pick the right language and speaker count, then click **Create minutes**.

### Notes & FAQ
* **Privacy:** Audio and transcripts are not uploaded. The app goes online only to download the model, check for updates and send feedback (the text and images you choose).
* **Summaries:** Memo does not summarize by itself. Text you paste into an online AI leaves your computer.
* **Speed:** A 52-minute file took about 20 minutes on a laptop with integrated Intel graphics.
* **Accuracy:** Always proofread names and numbers before sending minutes.
* **Data:** Stored in `Documents\Memo`.

### 🛠️ More Free Online Tools
Explore more free web utilities at **[Bokkie Tools](https://tools.bokkie.workers.dev/#/)**.

### Credits & License
Developed by **Bokkie** under the [MIT License](LICENSE). Memo uses OpenAI Whisper (model), whisper.cpp, faster-whisper, CTranslate2, sherpa-onnx, pyannote segmentation 3.0, 3D-Speaker CAM++, ONNX Runtime, PyAV/FFmpeg, pywebview, Pillow and python-docx. Each keeps its own license.
