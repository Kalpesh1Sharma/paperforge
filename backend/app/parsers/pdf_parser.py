"""Efficient page-by-page PDF text extraction using pypdf."""

from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.models.parsed_document import ParsedDocument, ParsedPageSpan
from app.parsers.base import BaseParser, PDFParsingError


class PDFParser(BaseParser):
    """Extract PDF text and metadata using a seekable file stream."""

    file_type = "pdf"

    def parse(self, file_path: Path) -> ParsedDocument:
        """Extract each PDF page in turn and return a unified document result."""
        path = self._validate_file_path(file_path)

        try:
            with self._create_text_buffer() as text_buffer:
                with path.open("rb") as stream:
                    document = PdfReader(stream)
                    if document.is_encrypted and not document.decrypt(""):
                        raise PDFParsingError(
                            "Password-protected PDFs are not supported: "
                            f"'{path.name}'."
                        )

                    page_spans: list[ParsedPageSpan] = []
                    for page_index, page in enumerate(document.pages):
                        if page_index:
                            text_buffer.write("\n")
                        # Text stream positions may count UTF-8 bytes instead of characters.
                        start_char = page_spans[-1].end_char + 1 if page_spans else 0
                        page_text = page.extract_text()
                        text_buffer.write(page_text)
                        page_spans.append(
                            ParsedPageSpan(
                                page_number=page_index + 1,
                                start_char=start_char,
                                end_char=start_char + len(page_text),
                            )
                        )

                    metadata = {
                        key[1].lower() + key[2:]: str(value)
                        for key, value in (document.metadata or {}).items()
                        if len(key) > 1 and value not in (None, "")
                    }
                    metadata["format"] = document.pdf_header.replace("-", " ")
                    page_count = len(document.pages)

                text_buffer.seek(0)
                extracted_text = text_buffer.read()
        except PDFParsingError:
            raise
        except (
            OSError, RuntimeError, ValueError, PyPdfError, KeyError, IndexError, TypeError
        ) as exc:
            raise PDFParsingError(f"Unable to parse PDF: '{path.name}'.") from exc

        parsed = self._build_document(
            file_path=path,
            extracted_text=extracted_text,
            page_count=page_count,
            metadata=metadata,
        )
        return parsed.model_copy(update={"pages": tuple(page_spans)})
