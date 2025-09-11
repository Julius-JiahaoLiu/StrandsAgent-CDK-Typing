from typing import Literal, Optional

from typing_extensions import TypedDict

from .citations import CitationsConfig

DocumentFormat = Literal["pdf", "csv", "doc", "docx", "xls", "xlsx", "html", "txt", "md"]

class DocumentSource(TypedDict):
    bytes: bytes

class DocumentContent(TypedDict, total=False):
    format: DocumentFormat
    source: DocumentSource
    name: str
    citations: Optional[CitationsConfig]
    context: Optional[str]

ImageFormat = Literal["png", "jpeg", "gif", "webp"]

class ImageSource(TypedDict):
    bytes: bytes

class ImageContent(TypedDict, total=False):
    format: ImageFormat
    source: ImageSource 

VideoFormat = Literal["flv", "mkv", "mov", "mpeg", "mpg", "mp4", "three_gp", "webm", "wmv"]

class VideoSource(TypedDict):
    bytes: bytes

class VideoContent(TypedDict):
    format: VideoFormat
    source: VideoSource
