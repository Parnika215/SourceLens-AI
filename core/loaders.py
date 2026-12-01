
import csv
import hashlib
import io
import ipaddress
import socket

from pathlib import Path
from urllib.parse import urlparse

import requests

from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document as DocxDocument

from langchain_core.documents import Document


def create_source_id(source_key):
    """Generate a stable ID for each source."""

    return hashlib.sha256(
        source_key.encode("utf-8")
    ).hexdigest()


def load_file(file_name, file_bytes):
    """
    Extract text from PDF, DOCX, TXT, MD and CSV.
    Returns a list of LangChain Documents.
    """

    extension = Path(file_name).suffix.lower()

    source_id = create_source_id(
        f"file:{file_name.casefold()}"
    )

    base_metadata = {
        "source_name": file_name,
        "source_type": extension.replace(".", ""),
        "source_id": source_id
    }

    documents = []

    # -----------------------
    # PDF LOADER
    # -----------------------

    if extension == ".pdf":

        reader = PdfReader(
            io.BytesIO(file_bytes)
        )

        if reader.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            if text.strip():

                metadata = {
                    **base_metadata,
                    "page": page_number
                }

                documents.append(
                    Document(
                        page_content=text,
                        metadata=metadata
                    )
                )

    # -----------------------
    # DOCX LOADER
    # -----------------------

    elif extension == ".docx":

        doc = DocxDocument(
            io.BytesIO(file_bytes)
        )

        content = []

        # Extract paragraphs
        for paragraph in doc.paragraphs:

            if paragraph.text.strip():
                content.append(paragraph.text)

        # Extract tables
        for table in doc.tables:

            for row in table.rows:

                row_text = " | ".join(
                    cell.text.strip()
                    for cell in row.cells
                )

                if row_text.strip():
                    content.append(row_text)

        text = "\n".join(content)

        if text.strip():

            documents.append(
                Document(
                    page_content=text,
                    metadata=base_metadata
                )
            )

    # -----------------------
    # TXT / MARKDOWN LOADER
    # -----------------------

    elif extension in [".txt", ".md"]:

        text = file_bytes.decode(
            "utf-8-sig",
            errors="replace"
        )

        if text.strip():

            documents.append(
                Document(
                    page_content=text,
                    metadata=base_metadata
                )
            )

    # -----------------------
    # CSV LOADER
    # -----------------------

    elif extension == ".csv":

        content = file_bytes.decode(
            "utf-8-sig",
            errors="replace"
        )

        reader = csv.DictReader(
            io.StringIO(content)
        )

        if not reader.fieldnames:
            raise ValueError(
                "CSV must contain column headers."
            )

        for row_number, row in enumerate(
            reader,
            start=1
        ):

            row_text = "\n".join(
                f"{key}: {value}"
                for key, value in row.items()
                if value is not None
            )

            if row_text.strip():

                metadata = {
                    **base_metadata,
                    "row": row_number
                }

                documents.append(
                    Document(
                        page_content=row_text,
                        metadata=metadata
                    )
                )

    else:

        raise ValueError(
            f"Unsupported format: {extension}"
        )

    if not documents:

        raise ValueError(
            "No readable text found in this file."
        )

    return documents


def validate_website_url(url):
    """
    Basic URL validation.
    Only allow public HTTP/HTTPS destinations.
    """

    parsed = urlparse(url)

    if parsed.scheme not in ["http", "https"]:
        raise ValueError(
            "Only HTTP and HTTPS URLs are supported."
        )

    if not parsed.hostname:
        raise ValueError("Invalid website URL.")

    if parsed.username or parsed.password:
        raise ValueError(
            "URLs containing credentials are not supported."
        )

    hostname = parsed.hostname

    if hostname.lower() == "localhost":
        raise ValueError(
            "Localhost URLs are not allowed."
        )

    try:

        addresses = socket.getaddrinfo(
            hostname,
            None
        )

        for address in addresses:

            ip = ipaddress.ip_address(
                address[4][0]
            )

            if not ip.is_global:
                raise ValueError(
                    "Private or local network URLs are not allowed."
                )

    except socket.gaierror as error:

        raise ValueError(
            "Could not resolve website hostname."
        ) from error

    return parsed.geturl()


def load_website(url):
    """
    Extract readable text from one public webpage.
    """

    url = validate_website_url(url)

    response = requests.get(
        url,
        timeout=20,
        headers={
            "User-Agent": "SourceLensAI/1.0"
        },
        allow_redirects=False
    )

    response.raise_for_status()

    content_type = response.headers.get(
        "Content-Type",
        ""
    )

    if "text/html" not in content_type.lower():

        raise ValueError(
            "The URL did not return an HTML webpage."
        )

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    # Remove irrelevant elements
    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript"
    ]):

        element.decompose()

    title = (
        soup.title.get_text(strip=True)
        if soup.title
        else url
    )

    text = soup.get_text(
        separator="\n",
        strip=True
    )

    if not text.strip():

        raise ValueError(
            "No readable text found on this webpage."
        )

    source_id = create_source_id(
        f"website:{url}"
    )

    metadata = {
        "source_name": title[:200],
        "source_type": "website",
        "source_id": source_id,
        "source_url": url
    }

    return [
        Document(
            page_content=text,
            metadata=metadata
        )
    ]
