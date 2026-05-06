import io
import logging
import tempfile
from email import policy as email_policy
from email.parser import BytesParser

from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from PIL import Image

from apps.attachments.models import Attachment
from apps.epic import sdk_api

logger = logging.getLogger(__name__)

IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "bmp", "svg", "webp", "tiff"}
TEXT_EXTENSIONS = {"txt", "csv", "log", "md", "json", "xml", "html", "htm"}
EMAIL_EXTENSIONS = {"msg", "eml"}
PDF_EXTENSIONS = {"pdf"}
OFFICE_EXTENSIONS = {"doc", "docx", "odt", "rtf", "xls", "xlsx", "ods"}
TIFF_EXTENSIONS = {"tif", "tiff"}

CONTENT_TYPES = {
    "pdf": "application/pdf",
    "tif": "image/tiff",
    "tiff": "image/tiff",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "gif": "image/gif",
    "bmp": "image/bmp",
    "svg": "image/svg+xml",
    "webp": "image/webp",
    "txt": "text/plain; charset=utf-8",
    "csv": "text/plain; charset=utf-8",
    "json": "application/json",
    "xml": "application/xml",
    "html": "text/html; charset=utf-8",
    "htm": "text/html; charset=utf-8",
    "msg": "application/vnd.ms-outlook",
    "eml": "message/rfc822",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def epic_attachment_id(attachment: Attachment) -> str:
    if not attachment.AttachmentID:
        raise Http404("Attachment has no Epic attachment ID.")
    return str(attachment.AttachmentID)


def primary_file_item(attachment: Attachment):
    for files in attachment.files_set.all():
        for item in files.filedetailitem_set.all():
            if item.FileName or item.Extension:
                return item
    return None


def resolve_extension(attachment: Attachment, file_name: str | None = None) -> str:
    item = primary_file_item(attachment)
    if item and item.Extension:
        return item.Extension.lstrip(".").lower()
    name = file_name or (item.FileName if item else None) or attachment.Description or ""
    if "." in name:
        return name.rsplit(".", 1)[-1].lower()
    return ""


def classify_preview_kind(ext: str) -> str:
    if ext in PDF_EXTENSIONS:
        return "pdf"
    if ext in IMAGE_EXTENSIONS or ext in TIFF_EXTENSIONS:
        return "image"
    if ext in TEXT_EXTENSIONS:
        return "text"
    if ext in EMAIL_EXTENSIONS:
        return "email"
    if ext in OFFICE_EXTENSIONS:
        return "office"
    return "unsupported"


def sniff_content(file_bytes: bytes) -> tuple[str, str, str]:
    """Return (preview_kind, content_type, detected_extension)."""
    if file_bytes.startswith(b"%PDF"):
        return "pdf", "application/pdf", "pdf"
    if file_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image", "image/png", "png"
    if file_bytes.startswith(b"\xff\xd8\xff"):
        return "image", "image/jpeg", "jpg"
    if file_bytes.startswith(b"GIF87a") or file_bytes.startswith(b"GIF89a"):
        return "image", "image/gif", "gif"
    if file_bytes.startswith(b"II*\x00") or file_bytes.startswith(b"MM\x00*"):
        return "image", "image/tiff", "tiff"
    if file_bytes.startswith(b"PK\x03\x04"):
        return "office", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"
    if file_bytes.startswith(b"From ") or file_bytes.startswith(b"Return-Path:"):
        return "email", "message/rfc822", "eml"
    try:
        file_bytes[:4096].decode("utf-8")
        return "text", "text/plain; charset=utf-8", "txt"
    except UnicodeDecodeError:
        pass
    return "unsupported", "application/octet-stream", ""


def content_type_for(ext: str) -> str:
    return CONTENT_TYPES.get(ext, "application/octet-stream")


def preview_kind_for_attachment(attachment: Attachment) -> str:
    """Infer preview type from filename/extension (no disk read)."""
    ext = resolve_extension(attachment)
    return classify_preview_kind(ext)


def preview_kind_from_bytes(file_bytes: bytes, fallback_ext: str = "") -> str:
    kind, _, _ = sniff_content(file_bytes[:16])
    if kind != "unsupported":
        return kind
    return classify_preview_kind(fallback_ext)


def prepare_inline_preview(raw: bytes, preview_kind: str) -> tuple[bytes, str, str]:
    """Normalize bytes for browser preview. Converts TIFF to PNG when needed."""
    sniffed_kind, content_type, _ = sniff_content(raw[:16])
    kind = sniffed_kind if sniffed_kind != "unsupported" else preview_kind

    if kind == "image" and (raw.startswith(b"II*\x00") or raw.startswith(b"MM\x00*")):
        try:
            image = Image.open(io.BytesIO(raw))
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGB")
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            return buffer.getvalue(), "image/png", "image"
        except Exception:
            logger.exception("Failed to convert TIFF for inline preview")

    if kind == "pdf":
        return raw, "application/pdf", "pdf"
    if kind == "image":
        return raw, content_type, "image"
    if kind == "text":
        return raw, content_type, "text"
    return raw, content_type, kind


def fetch_attachment_bytes(attachment: Attachment, db=None) -> tuple[str, bytes]:
    """Fetch attachment content from Epic into memory (no local persistence)."""
    epic_id = epic_attachment_id(attachment)
    item = primary_file_item(attachment)
    fallback_name = item.FileName if item and item.FileName else epic_id

    try:
        file_name, payload = sdk_api.fetch_attachment_file_bytes(epic_id, db)
        if payload:
            return file_name or fallback_name, payload
    except Exception:
        logger.debug("Epic attachment fetch failed for %s", epic_id, exc_info=True)

    raise Http404("File not found.")


def stream_bytes_response(
    file_bytes: bytes,
    *,
    content_type: str,
    file_name: str,
    as_attachment: bool,
) -> HttpResponse | FileResponse:
    buffer = io.BytesIO(file_bytes)
    disposition = "attachment" if as_attachment else "inline"
    response = FileResponse(
        buffer,
        content_type=content_type,
        as_attachment=as_attachment,
        filename=file_name,
    )
    response["Content-Disposition"] = f'{disposition}; filename="{file_name}"'
    response["Content-Length"] = str(len(file_bytes))
    return response


def build_email_preview_html(file_bytes: bytes, file_name: str) -> str:
    import extract_msg
    from extract_msg.exceptions import InvalidFileFormatError
    from olefile.olefile import NotOleFileError

    logging.getLogger("extract_msg").setLevel(logging.ERROR)

    if not file_name.lower().endswith((".msg", ".eml")):
        ext = resolve_extension_from_name(file_name)
        if ext not in EMAIL_EXTENSIONS:
            raise Http404("Attachment is not a supported email file.")

    def get_msg_body(msg_obj):
        if msg_obj.htmlBody:
            return msg_obj.htmlBody
        if msg_obj.rtfBody:
            try:
                from extract_msg.utils import rtf_to_text
                return f"<pre>{rtf_to_text(msg_obj.rtfBody)}</pre>"
            except Exception:
                return "<pre>(Unable to convert RTF)</pre>"
        if msg_obj.body:
            return f"<pre>{msg_obj.body}</pre>"
        return "<p>(No content available)</p>"

    def extract_msg_messages(msg_obj):
        messages = [{
            "subject": msg_obj.subject or "(No Subject)",
            "from": msg_obj.sender or "(Unknown Sender)",
            "to": msg_obj.to or "(Unknown Recipient)",
            "date": str(msg_obj.date) if msg_obj.date else "(No Date)",
            "body": get_msg_body(msg_obj),
        }]
        for att in msg_obj.attachments:
            try:
                if att.longFilename and att.longFilename.lower().endswith(".msg"):
                    nested = extract_msg.Message(att.data)
                    messages.extend(extract_msg_messages(nested))
            except Exception:
                continue
        return messages

    def extract_eml_message(bytes_data):
        eml = BytesParser(policy=email_policy.default).parsebytes(bytes_data)
        body = ""
        if eml.is_multipart():
            for part in eml.walk():
                ctype = part.get_content_type()
                if ctype == "text/html":
                    body = part.get_content()
                    break
                if ctype == "text/plain" and not body:
                    body = f"<pre>{part.get_content()}</pre>"
        else:
            body = f"<pre>{eml.get_content()}</pre>"

        return [{
            "subject": eml.get("subject", "(No Subject)"),
            "from": eml.get("from", "(Unknown Sender)"),
            "to": eml.get("to", "(Unknown Recipient)"),
            "date": str(eml.get("date", "(No Date)")),
            "body": body or "(No content available)",
        }]

    try:
        with tempfile.NamedTemporaryFile(suffix=".msg", delete=True) as temp_file:
            temp_file.write(file_bytes)
            temp_file.flush()
            msg = extract_msg.Message(temp_file.name)
            all_messages = extract_msg_messages(msg)
    except (InvalidFileFormatError, NotOleFileError):
        all_messages = extract_eml_message(file_bytes)

    html_content = ""
    for idx, message in enumerate(all_messages, 1):
        html_content += f"""
        <div style="margin-bottom: 2rem; padding: 10px; border-bottom: 1px solid #ccc;">
            <h4>{idx}. {message['subject']}</h4>
            <p><strong>From:</strong> {message['from']}</p>
            <p><strong>To:</strong> {message['to']}</p>
            <p><strong>Date:</strong> {message['date']}</p>
            <div style="white-space: pre-wrap; margin-top: 10px;">{message['body']}</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Email Preview</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 20px; color: #111; }}
    h4 {{ margin-bottom: 5px; }}
    p {{ margin: 2px 0; }}
  </style>
</head>
<body>{html_content}</body>
</html>"""


def resolve_extension_from_name(file_name: str) -> str:
    if "." in file_name:
        return file_name.rsplit(".", 1)[-1].lower()
    return ""


def build_download_response(attachment: Attachment, db=None) -> FileResponse:
    file_name, raw = fetch_attachment_bytes(attachment, db=db)
    ext = resolve_extension(attachment, file_name)
    sniffed_kind, sniffed_type, _ = sniff_content(raw[:16])
    content_type = sniffed_type if sniffed_kind != "unsupported" else content_type_for(ext)
    return stream_bytes_response(
        raw,
        content_type=content_type,
        file_name=file_name,
        as_attachment=True,
    )


def build_preview_response(attachment: Attachment, db=None):
    ext = resolve_extension(attachment)
    file_name, raw = fetch_attachment_bytes(attachment, db=db)
    kind = preview_kind_from_bytes(raw, ext)

    if kind == "email" or ext in EMAIL_EXTENSIONS:
        html = build_email_preview_html(raw, file_name)
        return HttpResponse(html, content_type="text/html; charset=utf-8")

    if kind == "unsupported" or kind == "office":
        return JsonResponse(
            {
                "preview_kind": kind,
                "extension": ext,
                "message": "Inline preview is not available for this file type. Download the file to open it.",
            },
            status=200,
        )

    preview_bytes, content_type, kind = prepare_inline_preview(raw, kind)

    if kind == "text":
        for encoding in ("utf-8", "latin-1"):
            try:
                text = preview_bytes.decode(encoding)
                break
            except UnicodeDecodeError:
                text = None
        if text is None:
            text = preview_bytes.decode("utf-8", errors="replace")
        return JsonResponse(
            {
                "preview_kind": "text",
                "file_name": file_name,
                "content": text,
                "content_type": content_type,
            }
        )

    return stream_bytes_response(
        preview_bytes,
        content_type=content_type,
        file_name=file_name,
        as_attachment=False,
    )


def preview_metadata(attachment: Attachment) -> dict:
    item = primary_file_item(attachment)
    ext = resolve_extension(attachment, item.FileName if item else None)
    return {
        "preview_kind": classify_preview_kind(ext),
        "file_extension": ext or None,
        "file_size": item.Length if item else None,
        "file_name": item.FileName if item else None,
    }
