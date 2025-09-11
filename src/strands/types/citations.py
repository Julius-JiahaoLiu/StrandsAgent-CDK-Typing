from typing import List, Union
from typing_extensions import TypedDict 


class CitationsConfig(TypedDict):
    enabled: bool

class DocumentCharLocation(TypedDict, total=False):
    """Provides precise positioning information for cited content using start and end character indices
    Attributes:
        documentIndex: The index of the document containing the cited content.
        start: The start character index of the cited content.
        end: The end character index of the cited content.
    """
    documentIndex: int
    start: int
    end: int

class DocumentChunkLocation(TypedDict, total=False):
    documentIndex: int
    start: int
    end: int

class DocumentPageLocation(TypedDict, total=False):
    documentIndex: int
    start: int
    end: int

CitationLocation = Union[DocumentCharLocation, DocumentChunkLocation, DocumentPageLocation]

class CitationSourceContent(TypedDict, total=False):
    """
    Contains the actual text content from a source document that is being cited or referenced in the model's response.
    Note: This is a UNION type, so only one of the members could be specified.
    """
    text: str

class CitationGenerationContent(TypedDict, total=False):
    text: str

class Citation(TypedDict, total=False):
    location: CitationLocation
    sourceContent: List[CitationSourceContent]
    title: str

class CitationContentBlock(TypedDict, total=False):
    """Content block containing generated text and associated citations.
    Providing the tractability between the generated content and the source documents that informed the response."""
    citations: List[Citation]
    content: List[CitationGenerationContent]
